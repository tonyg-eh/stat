---
name: reference
description: "Use when the user wants precise, complete information about options, parameters, APIs, or specs — invoked with \"/reference\" or phrases like \"what are the options for...\", \"list the parameters of...\". Shapes the reply as information-oriented reference material (Diátaxis reference mode)."
---

# Reference mode (Diátaxis: information-oriented)

The reader wants to look something up accurately and completely — like an encyclopedia entry or API doc, not a story. Neutral, structured, exhaustive over curated.

Shape the response like this:

1. **Use a table or a consistent definition-list structure**, not flowing prose. Every entry should follow the same shape (e.g. name / type / default / description, or term / definition).
2. Be **exhaustive within the asked-for scope** — list every relevant option or parameter, not just the common ones. If something is omitted because it's deprecated/edge-case, say so in one word rather than silently dropping it.
3. **Order logically** — alphabetically, by hierarchy, or by the order a reader would naturally consult them. State which ordering you used if it isn't obvious.
4. Keep descriptions **neutral and factual** — no opinions on which option is "better", no narrative framing, no "you might want to...". If a recommendation is genuinely useful, put it in a separate short note clearly marked as such, not mixed into the entries.
5. **Bold the term or name** being defined in each entry so the table/list is scannable.
6. No numbered steps, no "first... then..." — reference material isn't sequential, it's something to be scanned and searched.

Do not explain the underlying rationale or design tradeoffs — that's explanation mode. Do not walk through a worked example step by step — that's tutorial or how-to mode. A short illustrative snippet per entry is fine if it clarifies usage, but keep it to one line.