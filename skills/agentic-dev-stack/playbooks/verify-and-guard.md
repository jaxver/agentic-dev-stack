# Playbook: Verify and Guard

Use this loop whenever a change modifies behavior, adds or edits tests, or repairs a CI failure. The three tools run from requirement mapping down to static anti-reward-hacking checks so weak evidence fails early and explicitly.

## Check Order

1. **[`spec-kit-evidence`](https://github.com/jaxver/spec-kit-evidence) — pin results to requirements**
   - Feed commit-pinned JUnit XML, TRX, or `extra-results.yaml` artifacts into `spec-evidence`.
   - Confirm requirement IDs (`FR-###`, `SC-###`, `US<n>/AC<m>`) land in explicit states: `UNMAPPED`, `LINKED`, `PASSED`, `FAILED`, `BLOCKED`, or `STALE`.
   - Reject `STALE` passes from earlier commits; there is no coverage inference across revisions or unlinked tests.

2. **[`test-audit`](https://github.com/jaxver/test-audit) — inspect test substance**
   - Run `test-audit` on changed Python (AST) and C# (lexer) test files.
   - Review advisory findings: `no-outcome`, `weak-assertion`, `overlap`, `property-candidate`, `mock-hygiene`, and `timing`.
   - Attach offline mutation evidence (`test-audit-evidence/1`, `fermut`, `Stryker.NET`, `cargo-mutants`) when validating high-risk logic.

3. **[`agent-guardrails`](https://github.com/jaxver/agent-guardrails) — enforce anti-reward-hacking ratchets**
   - Run `agent-guardrails` across the diff and repo gates (14 checks plus the bundled 14-rule Python/C# `ast-grep` pack).
   - Catches: `assert-weakening`, `repair-commit-assertions`, `baseline-growth`, `fix-has-test`, `timing-guards`, `guarded-noqa`, `type-ignores`, `csharp-pragmas`, `swallowed-errors`, `subprocess-timeout`, `docstrings`, `structural-clones`, `ast-grep`, and `workflow-gates`.
   - Treat non-vacuous zero-scan failures as misconfigured paths or globs—fix the scan target, never silence the check.

## Shrink-Only Baseline Rules

- Baselines (including `.test-audit-baseline.json` and guardrail ratchets) may stay flat or shrink; they never grow to admit new debt.
- If a fix legitimately reduces findings, tighten the baseline in the same change so the gain locks in.
- A failing check is resolved by fixing the underlying code or test, never by adding unguarded `# noqa`, `# type: ignore`, C# pragmas, loosened assertions, or skipped workflow gates.
