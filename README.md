# Prompt Pruner

A portable Codex skill and Python 3 wrapper that makes `AGENTS.md` shorter without trusting vibes alone.

It generates balanced, terse, and caveman candidates; scores them with independent Codex evaluators; repairs the shortest safe candidate; and requires every final gate to pass before it can edit anything.

## Install as a Codex skill

Ask Codex:

> Install the `agents-md-autoresearch` skill from `https://github.com/daniphant/prompt-pruner/tree/main/skills/agents-md-autoresearch`.

Or clone the repository and copy `skills/agents-md-autoresearch` into `~/.agents/skills/`.

Requirements: Python 3.10+ and an installed, authenticated Codex CLI.

## Run directly

Dry-run the closest `AGENTS.md`:

```bash
python3 skills/agents-md-autoresearch/scripts/agents_md_autoresearch.py
```

Target a file and apply only after all gates pass:

```bash
python3 skills/agents-md-autoresearch/scripts/agents_md_autoresearch.py ./AGENTS.md --apply
```

Useful controls:

```bash
# One evaluator for a cheap smoke run
python3 skills/agents-md-autoresearch/scripts/agents_md_autoresearch.py --quick

# Add organization-specific must-pass behavior
python3 skills/agents-md-autoresearch/scripts/agents_md_autoresearch.py \
  --rubric ./agents-eval-rubric.md

# Choose another model route
python3 skills/agents-md-autoresearch/scripts/agents_md_autoresearch.py \
  --model gpt-5.6-sol --reasoning high
```

The default route is `gpt-5.6-luna` with medium reasoning and a visible `gpt-5.6-terra` fallback. Runs are read-only and ephemeral inside Codex. Applying resolves symlinks, creates a timestamped sibling backup, then replaces the target atomically. If no shorter candidate clears every gate, the result is `NO_CHANGE`; `--apply` never makes the target longer.

Each run writes a local JSON report containing the candidates and scores. Reports may contain private instructions; they are ignored by Git and are never published automatically.

## How it works

1. Extract a weighted behavioral contract from the current instructions.
2. Generate three progressively smaller replacements.
3. Evaluate all candidates independently and concurrently.
4. Select or repair the shortest safe candidate.
5. Run independent final regression gates, with up to two repair rounds by default.
6. Refuse `--apply` if any gate or imported `@...md` policy check fails.

No Python packages or API-key handling are required. The wrapper calls your local `codex exec` and uses its existing authentication.

## Privacy

The target `AGENTS.md` is submitted to the model configured through your Codex CLI. Do not run this against instructions containing material you would not send through that account.

## License

MIT
