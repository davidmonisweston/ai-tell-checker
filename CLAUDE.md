# Claude Code repository instructions

@docs/agent-workflow.md

The imported file is the canonical workflow for maintaining the checker and
using it to review prose. Read and follow it before doing any work in this
repository.

In particular:

- Treat this as a deterministic prose linter, not an AI-authorship detector.
- Preserve meaning, evidence, and the author's voice ahead of reducing findings.
- Keep the runtime standard-library-only unless the user explicitly approves a
  dependency.
- Run the verification appropriate to the files you change before reporting
  completion.

If a more deeply nested `CLAUDE.md` applies to files you are changing, follow it
as well; the more specific instruction wins where the two conflict.
