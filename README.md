# Prompt Pruner

Your `AGENTS.md` is a tax on every task. Make it smaller without making it weaker.

[![Prompt Pruner reduced a real AGENTS.md from 819 to 369 words](assets/agents-md-before-after.jpg)](https://diffs.com/)

Codex reads your instructions before it starts the work. As they accumulate, every task pays for repeated prose—and the rules that matter become harder to notice.

Prompt Pruner searches for the shortest rewrite that preserves the original behavior. It generates several cuts, tests them against an extracted behavioral contract, repairs the best one, and refuses to write unless every regression gate passes.

The example above is a real run on a global `AGENTS.md`: **819 → 369 words**, or **55% less context**, rendered with [`@pierre/diffs`](https://diffs.com/).

## Use it

Ask Codex:

> Install the `agents-md-autoresearch` skill from `https://github.com/daniphant/prompt-pruner/tree/main/skills/agents-md-autoresearch`.

Then ask:

> `$agents-md-autoresearch prune my AGENTS.md`

Or run it directly:

```bash
python3 skills/agents-md-autoresearch/scripts/agents_md_autoresearch.py ./AGENTS.md --apply
```

Runs are dry by default. `--apply` only writes a shorter candidate after all gates pass, creates a timestamped backup first, and replaces the target atomically. It uses your existing Codex CLI authentication; no Python packages or API-key setup required.

Requires Python 3.10+ and an authenticated Codex CLI. [MIT licensed](LICENSE).
