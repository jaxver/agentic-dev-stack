# Playbook: Parallel Fleet

Use this workflow when running concurrent coding agents across issues or worktrees with [`pi-agent-ops`](https://github.com/jaxver/pi-agent-ops), [`orca-factory`](https://github.com/jaxver/orca-factory), and [`orca-chief-of-staff`](https://github.com/jaxver/orca-chief-of-staff).

## Per-Lane Discipline (`pi-agent-ops`)

- Keep each `pi` worker bounded with:
  - `pi-ttsr` for regex stream/tool rules,
  - `pi-bg-jobs` for detached long-running commands with wake delivery,
  - `pi-compaction-router` to control context compaction,
  - `pi-goal-loop` for host-side bounded `/goal` iteration,
  - `pi-engineering-skills` (`critical-audit`, `ci-triage`) for repeatable checks.
- Start every delegated prompt with the path to `skills/agentic-dev-stack/worker.md`.

## Factory Orchestration (`orca-factory`)

- Route GitHub Issues through the single-writer `labels.transition()` state machine—never mutate lifecycle labels concurrently from ad-hoc scripts.
- Schedule work through overlap-aware Orca lanes so parallel edits do not collide on the same surface.
- Require convergence checks before PR composition.
- Keep humans in charge of PR approvals; `orca-factory` never auto-merges.
- Any change to issue lifecycle logic must stay consistent with `FactoryIssueLifecycle.tla`.

## Supervision (`orca-chief-of-staff`)

- Run `orca-cos` between turns using the 90/9/1 triage split: handle routine wakeups automatically, escalate ambiguous states via the local OpenAI-compatible judge, and surface only genuine decisions to a human.
- **Two-runtime separation:** keep automated worker calls on `orca_bin` and never mix them with the interactive desktop hub (`hub_bin`).
- **Fail-closed default:** start in `shadow` mode until observed triage matches expectations. Never disable hard blocks on irreversible mutations from auto-continue.
- **Durable outbox:** persist notifications and escalations to the SQLite outbox before acting, so crashes or restarts never drop a decision request or double-send.
- Watch canary outage probes before retrying stalled lanes; escalate infrastructure failures instead of churning worker retries.
