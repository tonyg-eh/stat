#!/usr/bin/env node
/**
 * Compare a branch with the commit where it left its base, using unpacked copies so the checkout's files stay untouched.
 *
 *   compare.mjs check <workdir> [base] [head]   list lint, type and format errors the base doesn't have
 *   compare.mjs serve <workdir> [base] [head]   run both dev servers until stopped, with playwright-core installed in <workdir>
 *
 * base defaults to origin/main, head to HEAD. Only committed work is compared.
 * Both copies share the checkout's node_modules, so a dependency change is only a warning, and serve updates its Vite cache.
 */
import { execFileSync, spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, realpathSync, rmSync, symlinkSync } from 'node:fs';
import { join, relative } from 'node:path';

const [mode, workdirArg, base = 'origin/main', head = 'HEAD'] = process.argv.slice(2);
if (!['check', 'serve'].includes(mode) || !workdirArg) {
  console.error('Usage: compare.mjs check|serve <workdir> [base] [head]');
  process.exit(2);
}

const PLAYWRIGHT = 'playwright-core@1.66.0';
const PORTS = { head: 5291, base: 5292 };
const MAX_BUFFER = 256 * 1024 * 1024;

const git = (...args) => execFileSync('git', args, { maxBuffer: MAX_BUFFER });
const repo = git('rev-parse', '--show-toplevel').toString().trim();
mkdirSync(workdirArg, { recursive: true });
const workdir = realpathSync(workdirArg);
// Comparing with the tip of base would blame the branch for errors fixed on base since they split.
const fork = git('merge-base', base, head).toString().trim();
const baseLabel = `${base} at ${fork.slice(0, 8)}`;

/** Unpacks a ref and links the untracked files it needs to run. */
function unpack(name, ref) {
  const dir = join(workdir, name);
  rmSync(dir, { recursive: true, force: true });
  mkdirSync(dir);
  execFileSync('tar', ['x', '-C', dir], { input: git('-C', repo, 'archive', ref) });
  for (const file of ['node_modules', '.env', '.env.local']) {
    if (existsSync(join(repo, file)) && !existsSync(join(dir, file))) {
      symlinkSync(join(repo, file), join(dir, file));
    }
  }
  return dir;
}

/** Runs a tool from the copy. These tools exit non-zero when they find errors, so the output decides. */
function run(dir, bin, args) {
  const result = spawnSync(join(dir, 'node_modules/.bin', bin), args, {
    cwd: dir,
    encoding: 'utf8',
    maxBuffer: MAX_BUFFER,
  });
  if (result.error) throw result.error;
  if (result.signal) throw new Error(`${bin} was stopped by ${result.signal}`);
  return result;
}

/** Stops the script when a tool's output is missing, so a crash never reads as "no new errors". */
function crashed(tool, { stdout, stderr }) {
  throw new Error(`${tool} did not finish:\n${(stderr || stdout).slice(-2000)}`);
}

// Each check returns { key, text }. The key leaves out line numbers, so moved code isn't new.
const CHECKS = {
  eslint(dir) {
    // Over its suppressed count, a file reports every match, old ones included. Count them all on both sides instead.
    rmSync(join(dir, 'eslint-suppressions.json'), { force: true });
    const result = run(dir, 'eslint', ['.', '-f', 'json']);
    if (!result.stdout.trimStart().startsWith('[')) crashed('eslint', result);
    return JSON.parse(result.stdout).flatMap(({ filePath, messages }) =>
      messages
        .filter(({ severity }) => severity === 2)
        .map(({ line, ruleId, message }) => {
          const file = relative(dir, filePath);
          return { key: `${file} ${ruleId} ${message}`, text: `${file}:${line} ${ruleId}: ${message}` };
        })
    );
  },
  'svelte-check'(dir) {
    const sync = run(dir, 'svelte-kit', ['sync']);
    if (sync.status !== 0) crashed('svelte-kit sync', sync);
    const result = run(dir, 'svelte-check', ['--tsconfig', './tsconfig.json', '--output', 'machine']);
    if (!/ COMPLETED /.test(result.stdout)) crashed('svelte-check', result);
    return [...result.stdout.matchAll(/^\d+ ERROR "(.*?)" (\d+):\d+ (.*)$/gm)].map(
      ([, file, line, message]) => ({ key: `${file} ${message}`, text: `${file}:${line} ${message}` })
    );
  },
  prettier(dir) {
    const result = run(dir, 'prettier', ['--list-different', '.']);
    // Files it can't parse go to stderr with exit code 2, the same code as a real crash.
    const unparsed = [...result.stderr.matchAll(/^\[error\] (\S.*?): (.+)$/gm)]
      .filter(([, file]) => existsSync(join(dir, file)))
      .map(([, file, message]) => ({ key: `${file} unparsed`, text: `${file} ${message}` }));
    if (result.status > 1 && !unparsed.length) crashed('prettier', result);
    const unformatted = result.stdout.split('\n').filter(Boolean);
    return [...unformatted.map((file) => ({ key: file, text: file })), ...unparsed];
  },
};

/** Errors in head beyond those the base already has, counting repeats. */
function newErrors(headErrors, baseErrors) {
  const known = new Map();
  for (const { key } of baseErrors) known.set(key, (known.get(key) ?? 0) + 1);
  return headErrors.filter(({ key }) => {
    const left = known.get(key) ?? 0;
    if (left) known.set(key, left - 1);
    return !left;
  });
}

const dirs = { head: unpack('head', head), base: unpack('base', fork) };
if (git('-C', repo, 'diff', '--name-only', fork, head, '--', 'package.json', 'pnpm-lock.yaml').length) {
  console.warn('Warning: dependencies differ between the two, but both copies use the checkout\'s node_modules.');
}

if (mode === 'check') {
  for (const [tool, check] of Object.entries(CHECKS)) {
    const [headErrors, baseErrors] = [check(dirs.head), check(dirs.base)];
    const added = newErrors(headErrors, baseErrors);
    console.log(`${tool}: ${added.length} new (${headErrors.length} on ${head}, ${baseErrors.length} on ${baseLabel})`);
    added.forEach(({ text }) => console.log(`  ${text}`));
  }
} else {
  execFileSync('npm', ['install', '--prefix', workdir, '--no-save', '--silent', PLAYWRIGHT]);
  for (const [name, dir] of Object.entries(dirs)) {
    const args = ['dev', '--port', String(PORTS[name]), '--strictPort'];
    const server = spawn(join(dir, 'node_modules/.bin/vite'), args, { cwd: dir, stdio: 'inherit' });
    server.on('exit', () => process.exit(1));
    process.on('exit', () => server.kill());
    console.log(`${name} (${name === 'head' ? head : baseLabel}): http://localhost:${PORTS[name]}`);
  }
  for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => process.exit(0));
}
