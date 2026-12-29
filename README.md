# agentic-dev-stack

[![CI](https://github.com/jaxver/agentic-dev-stack/actions/workflows/ci.yml/badge.svg)](https://github.com/jaxver/agentic-dev-stack/actions/workflows/ci.yml)

Umbrella manifest and architecture guide for a nine-repository, local-first agentic development stack. Each component owns one narrow stage of the software delivery loop—from compiler-accurate code navigation and headless agent supervision to requirement traceability, static anti-reward-hacking ratchets, formally modeled PR batching, and runner observability.

Repositories evolve independently and stay decoupled: [`stack.json`](stack.json) is the single source of truth for names, lifecycle order, languages, licenses, and URLs, and [`scripts/clone-stack.sh`](scripts/clone-stack.sh) clones all (or a subset) of them on demand.

## End-to-End Loop

```mermaid
flowchart LR
    N["1. Navigate<br/>symbolgraph-mcp"] --> R["2. Run<br/>pi-agent-ops"]
    R --> O["3. Orchestrate<br/>orca-factory"]
    O --> S["4. Supervise<br/>orca-chief-of-staff"]
    S --> T["5. Trace<br/>spec-kit-evidence"]
    T --> A["6. Audit tests<br/>test-audit"]
    A --> E["7. Enforce<br/>agent-guardrails"]
    E --> L["8. Land<br/>gh-batch-merge"]
    L --> B["9. Observe<br/>ciDash"]
    B -->|"queue, flake, & retry signals"| O
```

1. **Navigate ([`symbolgraph-mcp`](https://github.com/jaxver/symbolgraph-mcp))** — Coding agents query a local symbol graph over MCP stdio or CLI instead of grepping raw files. Optional Roslyn analysis supplies compiler-resolved C# callers, implementations, and dispatch paths.
2. **Run ([`pi-agent-ops`](https://github.com/jaxver/pi-agent-ops))** — Lightweight extensions and skills keep individual `pi` agent sessions disciplined with stream rules, detached job wake delivery, compaction routing, and bounded `/goal` loops.
3. **Orchestrate ([`orca-factory`](https://github.com/jaxver/orca-factory))** — GitHub Issues move through a single-writer label state machine into overlap-aware Orca agent lanes with convergence checks and PR composition, keeping humans in charge of approvals.
4. **Supervise ([`orca-chief-of-staff`](https://github.com/jaxver/orca-chief-of-staff))** — A between-turns 90/9/1 daemon triages idle and stalled workers using a local OpenAI-compatible judge, escalates decisions through a durable outbox, and enforces hard blocks on irreversible actions.
5. **Trace ([`spec-kit-evidence`](https://github.com/jaxver/spec-kit-evidence))** — Commit-pinned JUnit, TRX, and extra result artifacts are joined back to requirement IDs (`FR-###`, `SC-###`, `US<n>/AC<m>`) so stale passes never masquerade as current evidence.
6. **Audit tests ([`test-audit`](https://github.com/jaxver/test-audit))** — Zero-dependency static inspection flags missing assertions, mock-only checks, tautologies, and subsumed overlap in Python and C# tests, with optional offline mutation evidence.
7. **Enforce ([`agent-guardrails`](https://github.com/jaxver/agent-guardrails))** — Fourteen anti-reward-hacking and shrink-only ratchet checks (plus a 14-rule Python/C# [`ast-grep`](https://github.com/ast-grep/ast-grep) pack) block weakened assertions, silent error swallowing, missing subprocess timeouts, and widening baselines.
8. **Land ([`gh-batch-merge`](https://github.com/jaxver/gh-batch-merge))** — Approved PRs batch through heavy-CI admission control, bisect-on-red isolation, tiered auto-merge, and merge-integrity stale-revert guards backed by three TLA+ models.
9. **Observe ([`ciDash`](https://github.com/jaxver/ciDash))** — A local Express + `node:sqlite` + React dashboard tracks runner utilization, queue versus execution time, retry waste, and optional SSH host metrics, feeding operational signal back into planning and orchestration.

## Stack Components

| Repo | Stage | Language | Key highlights |
| --- | --- | --- | --- |
| [symbolgraph-mcp](https://github.com/jaxver/symbolgraph-mcp) | Navigate | Rust / C# (.NET 10) | 6-tool MCP stdio + CLI retrieval (`code_context`, `code_find`, `code_relationships`, `code_impact`, `code_tests`, `repo_status`); immutable generation store outside the repo; optional Roslyn worker for compiler-resolved C# semantics; `smart_context_v2` default profile; derived from vendored `tokensave-core` v0.1.9. |
| [pi-agent-ops](https://github.com/jaxver/pi-agent-ops) | Run | TypeScript (Node >= 22.6) | 5 `pi` packages: `pi-ttsr` (regex stream/tool rules), `pi-bg-jobs` (detached jobs + wake delivery), `pi-compaction-router`, `pi-goal-loop` (host-side loop guard), and `pi-engineering-skills` (`critical-audit`, `ci-triage`). Zero-dependency stubbed tests. |
| [orca-factory](https://github.com/jaxver/orca-factory) | Orchestrate | Python 3.11+ / TLA+ | Label-driven factory for GitHub Issues and Orca lanes; single-writer `labels.transition()` state machine; overlap-aware scheduling; convergence checks; TLA+ model `FactoryIssueLifecycle.tla` (9 scenarios, 3 real defects caught); pure stdlib runtime; never auto-merges PRs. |
| [orca-chief-of-staff](https://github.com/jaxver/orca-chief-of-staff) | Supervise | Python 3.11+ | 90/9/1 triage daemon (`orca-cos`) with local OpenAI-compatible judge; fail-closed `shadow` default; two-runtime separation (`orca_bin` vs `hub_bin`); persist-before-act SQLite outbox; canary outage probes; optional MCP bridge, native Pi question socket, `orca.work_completed` outcomes, and `github.pr_mention` intake. |
| [spec-kit-evidence](https://github.com/jaxver/spec-kit-evidence) | Trace | Python 3.11+ | Spec Kit extension (4 `/speckit.evidence.*` commands, 3 hooks) + `spec-evidence` CLI; commit-pinned states (`UNMAPPED`, `LINKED`, `PASSED`, `FAILED`, `BLOCKED`, `STALE`) across JUnit XML, TRX, and `extra-results.yaml`; no coverage inference. |
| [test-audit](https://github.com/jaxver/test-audit) | Audit tests | Python 3.11+ | Static checker for Python (AST) and C# (lexer) tests with zero runtime dependencies; shrink-only `.test-audit-baseline.json` baseline; advisory categories (`no-outcome`, `weak-assertion`, `overlap`, `property-candidate`, `mock-hygiene`, `timing`); optional offline mutation evidence (`test-audit-evidence/1`, [`fermut`](https://pypi.org/project/fermut/), [`Stryker.NET`](https://github.com/stryker-mutator/stryker-net), [`cargo-mutants`](https://github.com/sourcefrog/cargo-mutants)). |
| [agent-guardrails](https://github.com/jaxver/agent-guardrails) | Enforce | Python 3.11+ | 14 anti-reward-hacking & shrink-only ratchet checks (`assert-weakening`, `repair-commit-assertions`, `baseline-growth`, `fix-has-test`, `timing-guards`, `guarded-noqa`, `type-ignores`, `csharp-pragmas`, `swallowed-errors`, `subprocess-timeout`, `docstrings`, `structural-clones`, `ast-grep`, `workflow-gates`); bundled 14-rule Python/C# [`ast-grep`](https://github.com/ast-grep/ast-grep) pack; non-vacuous zero-scan failures. |
| [gh-batch-merge](https://github.com/jaxver/gh-batch-merge) | Land | Python 3.11+ / TLA+ | Standalone PR batching CLI (`gh-batch-merge`) with bisect-on-red, tiered auto-merge, heavy-CI admission control, merge-integrity stale-revert guard, and 3 TLA+ formal models (`user-batch-and-pr-stage`, `ci-merge-batch-and-dedupe`, `review-and-admission`). |
| [ciDash](https://github.com/jaxver/ciDash) | Observe | TypeScript / JavaScript (Node >= 22.13, React) | Self-hosted dashboard for self-hosted GitHub Actions runners (42 tests); fact-table SQLite history bisecting past GitHub's 1000-result cap; job-derived durations and branch-attributed PRs; optional read-only SSH probes (`docker stats` / PowerShell); Prometheus `GET /metrics`. |

**Maturity notes:** `symbolgraph-mcp` (v0.1.0) and `spec-kit-evidence` (v0.1.0) are marked experimental. `pi-agent-ops` packages are not yet published to npm (`private: true`). `ciDash` is unauthenticated by design and meant for trusted networks or behind an authenticating reverse proxy.

## Why This Stack?

- **Deterministic guardrails over prompt prose.** Rules that matter—label transitions, assertion integrity, timeout enforcement, commit-pinned evidence—are enforced by code and CI exit codes rather than hoping agents remember instructions.
- **Compiler-accurate retrieval.** `symbolgraph-mcp` separates syntax-resolved links from Roslyn compiler-resolved C# dispatch and never silently falls back to name matching when resolution is ambiguous or unavailable.
- **Four TLA+ formal models with mutant counterexamples.** Across `orca-factory` (`FactoryIssueLifecycle.tla`, which caught `ParkKeepsRevise`, `NoRecheck`, and `HumanDuringBuild`) and `gh-batch-merge` (`user-batch-and-pr-stage`, `ci-merge-batch-and-dedupe`, `review-and-admission`), concurrent state transitions and admission rules are model-checked rather than left to intuition.
- **Two-runtime safety.** `orca-chief-of-staff` isolates worker automation (`orca_bin`) from the interactive desktop hub (`hub_bin`), defaults to fail-closed `shadow` mode, persists outbox messages before acting, and hard-blocks irreversible mutations from auto-continue.
- **Shrink-only ratchets.** `agent-guardrails` and `test-audit` lock existing debt in place so agents and humans can ship incrementally without growing suppressions, weak assertions, or baseline files.
- **Local-first.** Code indexes, triage state, SQLite outboxes, CI history, and test scans stay on local hardware with no remote indexing or source upload.

## Trigger -> Tool

Use [`skills/agentic-dev-stack/SKILL.md`](skills/agentic-dev-stack/SKILL.md) as the router skill to pick the narrowest tool and playbook for a task:

| Trigger | Tool | Playbook |
| --- | --- | --- |
| Navigating code, callers, implementations, blast radius, or related tests | [`symbolgraph-mcp`](https://github.com/jaxver/symbolgraph-mcp) | — |
| Keeping a single `pi` session bounded & clean | [`pi-agent-ops`](https://github.com/jaxver/pi-agent-ops) | [`parallel-fleet.md`](skills/agentic-dev-stack/playbooks/parallel-fleet.md) |
| Running issue-to-PR factory lanes | [`orca-factory`](https://github.com/jaxver/orca-factory) | [`parallel-fleet.md`](skills/agentic-dev-stack/playbooks/parallel-fleet.md) |
| Supervising idle/stalled workers & escalations | [`orca-chief-of-staff`](https://github.com/jaxver/orca-chief-of-staff) | [`parallel-fleet.md`](skills/agentic-dev-stack/playbooks/parallel-fleet.md) |
| Pinning test evidence to requirement IDs | [`spec-kit-evidence`](https://github.com/jaxver/spec-kit-evidence) | [`verify-and-guard.md`](skills/agentic-dev-stack/playbooks/verify-and-guard.md) |
| Auditing weak/mock-only tests | [`test-audit`](https://github.com/jaxver/test-audit) | [`verify-and-guard.md`](skills/agentic-dev-stack/playbooks/verify-and-guard.md) |
| Blocking weakened asserts, suppressions, missing timeouts, or bad CI gates | [`agent-guardrails`](https://github.com/jaxver/agent-guardrails) | [`verify-and-guard.md`](skills/agentic-dev-stack/playbooks/verify-and-guard.md) |
| Batching & landing parallel PRs safely | [`gh-batch-merge`](https://github.com/jaxver/gh-batch-merge) | [`batch-and-land.md`](skills/agentic-dev-stack/playbooks/batch-and-land.md) |
| Inspecting runner utilization, queue time, and retries | [`ciDash`](https://github.com/jaxver/ciDash) | [`batch-and-land.md`](skills/agentic-dev-stack/playbooks/batch-and-land.md) |

## Quickstart

### Install as a Plugin

This repo doubles as a cross-harness plugin shipping the router skill (`SKILL.md`), subagent kickoff preamble (`worker.md`), and three workflow playbooks under [`skills/agentic-dev-stack/`](skills/agentic-dev-stack/).

- **Claude Code:**
  ```text
  /plugin marketplace add jaxver/agentic-dev-stack
  /plugin install agentic-dev-stack@agentic-dev-stack
  ```
- **Cursor:** Install or load this repository as a plugin via [`.cursor-plugin/plugin.json`](.cursor-plugin/plugin.json).
- **Pi:** Copy or symlink the skill directory into your skills path:
  ```sh
  ln -s "$(pwd)/skills/agentic-dev-stack" ~/.pi/agent/skills/agentic-dev-stack
  ```
- **Full source checkout:** Clone the component repos with `./scripts/clone-stack.sh` below.

### Clone Repositories

Clone all nine repositories into the current directory (or pass `--dir`):

```sh
./scripts/clone-stack.sh
./scripts/clone-stack.sh --dir ~/dev/stack
```

Clone a subset by name:

```sh
./scripts/clone-stack.sh --dir ~/dev/stack --only symbolgraph-mcp,agent-guardrails
```

Preview commands without touching the filesystem or git state:

```sh
./scripts/clone-stack.sh --dry-run
./scripts/clone-stack.sh --submodules --dry-run
```

### Why `stack.json` instead of committed submodules?

While the nine repositories evolve independently, committed git submodules create stale SHA pointers and noisy cross-repo bump commits every time a component ships a fix. Keeping `stack.json` as the single source of truth lets you clone fresh heads or a selected subset cleanly. Once all nine repositories are live on GitHub, `./scripts/clone-stack.sh --submodules` is ready if you want a pinned umbrella checkout via `git submodule add`.

## Verification

Validate the manifest, README parity, POSIX shell syntax, lint rules, and license headers:

```sh
pytest -q
sh -n scripts/clone-stack.sh
uvx ruff@0.17.8 check scripts tests
uvx reuse lint
```

## Credits & Inspirations

- **[TokenSave](https://github.com/tokensave-dev/tokensave-core)** (`tokensave-core`) — vendored indexing, parsing, and storage engine behind `symbolgraph-mcp`.
- **Lauren Tan (`@poteto`)** — [`pstack`](https://github.com/cursor/plugins/tree/main/pstack), inspiration for the trigger-routed `SKILL.md` + `worker.md` + `playbooks/` + cross-harness plugin manifest layout.
- **[Matt Pocock](https://github.com/mattpocock/skills)** — [`software-factory`](https://github.com/mattpocock/skills) vocabulary/method (`orca-factory`) and dual-track 90/9/1 Chief of Staff pattern (`orca-chief-of-staff`).
- **[Igor Warzocha (`howaboua`)](https://github.com/IgorWarzocha/howaboua-agent-stuff)** — `howaboua-agent-stuff`, inspiration for the optional MCP-to-Dot bridge in `orca-chief-of-staff`.
- **Orca** — worktree, terminal, and worker runtime used by `orca-factory` and `orca-chief-of-staff`.
- **[Pi](https://pi.dev)** — coding agent runtime and ecosystem targeted by `pi-agent-ops` (including inspirations from [`fl4p/pi-extensions`](https://github.com/fl4p/pi-extensions), [Oh My Pi](https://github.com/can1357/oh-my-pi), and [`pi-goal`](https://github.com/Michaelliv/pi-goal)).
- **[Spec Kit](https://github.com/github/spec-kit)** (`github/spec-kit`) — specification workflow extended by `spec-kit-evidence`.
- **Static & mutation tooling** — [`ast-grep`](https://github.com/ast-grep/ast-grep), [`Stryker.NET`](https://github.com/stryker-mutator/stryker-net), [`fermut`](https://pypi.org/project/fermut/), and [`cargo-mutants`](https://github.com/sourcefrog/cargo-mutants) used by `agent-guardrails` and `test-audit`.

## License

MIT — Copyright (c) 2026 jaxver. See [`LICENSE`](LICENSE) and [`LICENSES/MIT.txt`](LICENSES/MIT.txt). Component repositories carry their own licenses and third-party notices.
