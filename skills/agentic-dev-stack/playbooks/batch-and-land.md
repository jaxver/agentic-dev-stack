# Playbook: Batch and Land

Use this workflow to land approved parallel PRs safely with [`gh-batch-merge`](https://github.com/jaxver/gh-batch-merge) and diagnose runner bottlenecks or flakes with [`ciDash`](https://github.com/jaxver/ciDash).

## Landing Batches (`gh-batch-merge`)

1. **Batch inside a dock window.** Group ready, approved PRs into a single batch rather than racing individual pushes against `main`. Use heavy-CI admission control so expensive suites do not saturate runners.
2. **Inspect inclusion decisions with `gh-batch-merge explain`.** Before blaming a PR or runner, check why a PR was queued, held, deferred, or evicted from the batch.
3. **Isolate failures with bisect-on-red (`gh-batch-merge bisect` and `gh-batch-merge batch`).** When a combined batch fails CI, bisect the batch deterministically to identify the offending PR instead of dropping the whole queue or rerunning blindly.
4. **Land only through `merge-integrity` guards.** Rely on tiered auto-merge and the stale-revert guard so concurrent rebases or late merges cannot silently drop an earlier commit's changes.
5. **Preserve formal invariants.** Workflow adjustments must respect the three TLA+ models in `gh-batch-merge`: `user-batch-and-pr-stage`, `ci-merge-batch-and-dedupe`, and `review-and-admission`.

## Diagnosing CI Bottlenecks (`ciDash`)

- Read runner utilization alongside **queue time vs. execution time**:
  - High queue time with healthy execution means admission pressure or insufficient runner capacity—tighten batching or tune heavy-CI admission.
  - Rising execution time or retry waste points to flaky tests or regressions—send concrete jobs back through `test-audit` and `agent-guardrails`.
- Use the fact-table SQLite history (which bisects past GitHub's 1000-result cap) and branch-attributed PR timings rather than hand-sampling recent workflow runs.
- Check optional read-only SSH host metrics (`docker stats` / PowerShell) and `GET /metrics` when hardware contention is suspected.
- Keep `ciDash` on trusted local networks or behind an authenticating reverse proxy; it is unauthenticated by design.
