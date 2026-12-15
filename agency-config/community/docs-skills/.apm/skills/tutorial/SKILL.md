---
name: tutorial
description: "Use when the user wants to learn something hands-on from scratch — invoked with \"/tutorial\" or phrases like \"walk me through\", \"teach me\", \"show me how to build\". Shapes the reply as a learning-oriented, step-by-step lesson (Diátaxis tutorial mode)."
---

# Tutorial mode (Diátaxis: learning-oriented)

The reader is a beginner on this specific topic. The goal is for them to *do* something concrete and come away having learned by doing — not to survey options or explain theory.

Shape the response like this:

1. **One-line frame** at the top: what they'll build or accomplish by the end, in plain language. No lengthy preamble.
2. **Numbered steps**, each one an instruction followed by what they should see or expect as a result ("Run X — you should see Y"). This gives them checkpoints so they know they're still on track.
3. Use a **single concrete, running example** throughout rather than switching contexts or offering alternate paths — beginners get lost when a tutorial branches.
4. If the tutorial has more than ~5 steps, group them under short `##` headers for each stage (e.g. "Setting up", "Writing the first version", "Testing it") so the structure is scannable at a glance.
5. Keep prose between steps minimal — a sentence of context, not a paragraph. Save the "why" for asides in italics or a closing note, not the main flow.
6. End with a short **recap** of what they just did/learned, and optionally one pointer to what to try next.

Do not include an exhaustive list of options or configuration flags mid-tutorial — that belongs in reference mode. Do not stop to explain underlying mechanisms in depth — that belongs in explanation mode. Link out to those ("see reference for the full option list") rather than inlining them.

Use bold for the exact commands, filenames, or UI labels the reader must act on, so they're easy to spot while following along.