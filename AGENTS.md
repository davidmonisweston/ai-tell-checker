# Codex repository instructions

Before doing any work in this repository, read and follow
[`docs/agent-workflow.md`](docs/agent-workflow.md). It is the canonical workflow
for maintaining the checker and using it to review prose.

In particular:

- Treat this as a deterministic prose linter, not an AI-authorship detector.
- Preserve meaning, evidence, and the author's voice ahead of reducing findings.
- Keep the runtime standard-library-only unless the user explicitly approves a
  dependency.
- Run the verification appropriate to the files you change before reporting
  completion.

If a more deeply nested `AGENTS.md` applies to files you are changing, follow it
as well; the more specific instruction wins where the two conflict.
