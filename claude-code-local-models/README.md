# Claude Code + local models: research (2026-12-07)

Research on pairing Claude Code with local Ollama models to cut cost without losing quality. Every claim carries a source URL; claims without one are labeled "inferred".

## Start here

- [Report](reports/Claude%20Code%20with%20local%20models.md): seven ranked actions, where the Claude Code bill goes, ten local jobs for a platform-engineering stack, what not to do, plugin upgrades, and a tools table.
- [Research notes](research_notes/Claude%20Code%20with%20local%20models/): the sources behind the report, one file per topic. `verification.md` re-checked the high-stakes claims; where it disagrees with another note, it wins.
- [tools/claude_cost_split.py](tools/claude_cost_split.py): measures your own Claude Code cost split (re-read context vs new context vs output, and which tools produce the most output) from local transcripts. Python 3 standard library only, no network calls, prints totals only.

## Run the script

```bash
python3 tools/claude_cost_split.py --selftest   # prints "selftest ok"
python3 tools/claude_cost_split.py              # last 30 days of ~/.claude/projects
```

## For an agent

Read the report first, and open a note only when you need the source behind a claim. Facts are as of 2026-12-07; prices and versions change quickly, so recheck them before acting.
