# Worker Kickoff Preamble

Read this file first before modifying code or running commands.

- **Goal and scope:** Restate the task in one sentence and pick the smallest change that solves it. Leave unrelated code, formatting, and configs alone.
- **Navigate structurally first:** When [`symbolgraph-mcp`](https://github.com/jaxver/symbolgraph-mcp) is available, query `code_context`, `code_find`, `code_relationships`, `code_impact`, and `code_tests` before falling back to raw grep.
- **Respect resolution labels:** Treat compiler-resolved relationships separately from syntax-only or ambiguous matches; do not guess across unresolved edges.
- **Verify against reality:** Run the narrowest relevant real command, test suite, or artifact check on the current revision. Do not cite stale output or inferred coverage.
- **Protect the checks:**
  - Never weaken, delete, or skip assertions to make a failing test pass.
  - Never add silent error swallowing, unchecked suppressions, or blind retries.
  - Never grow shrink-only baselines (`.test-audit-baseline.json`, guardrail ratchets).
- **Keep boundaries intact:** Stay local, do not touch unrelated repos or tracked metadata, and never bypass fail-closed guards or human merge gates.
- **Report crisply:** Return:
  1. Files changed (and why each edit was necessary).
  2. Exact commands run with exit status and key output.
  3. Any check not run, unresolved ambiguity, or remaining risk.
