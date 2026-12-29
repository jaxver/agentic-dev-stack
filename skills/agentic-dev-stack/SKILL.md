---
name: agentic-dev-stack
description: Route coding, orchestration, verification, guardrail, PR-batching, and CI observability tasks to the right tool and playbook in the local-first 9-repo agentic-dev-stack.
---

# agentic-dev-stack

Router skill for the nine-repository, local-first delivery stack. Match the task to one tool, open the linked playbook before executing multi-step workflows, and keep changes inside the smallest verified slice.

## Trigger -> Tool / Playbook

| Trigger | Tool | Playbook |
| --- | --- | --- |
| Navigating code, finding callers, implementations, blast radius, or related tests | [`symbolgraph-mcp`](https://github.com/jaxver/symbolgraph-mcp) | — |
| Keeping a single `pi` session bounded with stream rules, detached jobs, compaction, or `/goal` loops | [`pi-agent-ops`](https://github.com/jaxver/pi-agent-ops) | [`playbooks/parallel-fleet.md`](playbooks/parallel-fleet.md) |
| Driving GitHub Issues through overlap-aware factory lanes and PR composition | [`orca-factory`](https://github.com/jaxver/orca-factory) | [`playbooks/parallel-fleet.md`](playbooks/parallel-fleet.md) |
| Triaging idle or stalled workers, escalations, and outage signals | [`orca-chief-of-staff`](https://github.com/jaxver/orca-chief-of-staff) | [`playbooks/parallel-fleet.md`](playbooks/parallel-fleet.md) |
| Pinning JUnit, TRX, or extra test artifacts to requirement IDs (`FR-###`, `SC-###`, `US<n>/AC<m>`) | [`spec-kit-evidence`](https://github.com/jaxver/spec-kit-evidence) | [`playbooks/verify-and-guard.md`](playbooks/verify-and-guard.md) |
| Auditing Python or C# tests for missing assertions, mock-only checks, tautologies, or overlap | [`test-audit`](https://github.com/jaxver/test-audit) | [`playbooks/verify-and-guard.md`](playbooks/verify-and-guard.md) |
| Blocking weakened assertions, new suppressions, swallowed errors, missing subprocess timeouts, or weak CI gates | [`agent-guardrails`](https://github.com/jaxver/agent-guardrails) | [`playbooks/verify-and-guard.md`](playbooks/verify-and-guard.md) |
| Batching, bisecting, admitting, and landing parallel PRs without stale reverts | [`gh-batch-merge`](https://github.com/jaxver/gh-batch-merge) | [`playbooks/batch-and-land.md`](playbooks/batch-and-land.md) |
| Inspecting runner utilization, queue vs. execution time, retry waste, or host bottlenecks | [`ciDash`](https://github.com/jaxver/ciDash) | [`playbooks/batch-and-land.md`](playbooks/batch-and-land.md) |

## Non-negotiables

1. **State the goal and smallest change first.** Name what you are changing, what you are leaving untouched, and the exact check that proves it.
2. **Prove against real artifacts and commands, never proxies.** A passing check cites an actual command, commit, or artifact on the current revision—never cached memory, inferred coverage, or an unverified summary.
3. **Never weaken the bar to go green.** Do not relax assertions, swallow exceptions, add blind retries or suppressions, or inflate baselines to make CI pass.
4. **Prime every subagent with `worker.md`.** Put the path to `skills/agentic-dev-stack/worker.md` on the first line of every subagent kickoff prompt so delegated lanes inherit the same constraints.
