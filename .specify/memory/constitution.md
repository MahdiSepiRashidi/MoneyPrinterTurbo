# MoneyPrinterTurbo Constitution

<!--
Sync Impact Report
==================
Version change: 0.0.0 (template) → 1.0.0 (initial ratification)

Modified principles:
- (none; template placeholders replaced with concrete content)

Added sections:
- Core Principles I–V: Test-Scoped Execution, Trello-First Task Workflow,
  LLM Provider Abstraction, Video Pipeline Integrity, Observability &
  Error Propagation
- Additional Constraints: Python 3.11+, FFmpeg helper, API key policy,
  Trello board ARI
- Development Workflow: Trello-first flow, graphify update rule, scoped
  test execution, PR review gate, plan reference
- Governance: amendment procedure, versioning policy, compliance review
- Deferred TODOs: none; all placeholders resolved
-->

## Core Principles

### I. Test-Scoped Execution
All test runs must be scoped to the features being added or modified. Full test-suite
execution MUST NOT be triggered as part of a feature task; only the test files
directly related to the changed functionality are run. Rationale: the project is under
active feature development and the full suite includes integration tests that depend
on external services; running them on every change slows iteration and produces
false failures unrelated to the current work.

### II. Trello-First Task Workflow
Before starting any task work, the corresponding Trello card MUST be located and its
description ("Done when" checklist) treated as the source of truth. In-repo
`plan/*.md` documents remain the architectural reference. When a card and a plan
conflict, the card takes precedence and the discrepancy MUST be noted. Rationale:
cards are maintained in real time and carry the most current acceptance criteria;
plans are static and may lag behind decisions made during execution.

### III. LLM Provider Abstraction
All LLM and media-provider integrations MUST be exposed through the project's
provider abstraction layer (`LLMProviderSpec` and equivalent provider interfaces).
Direct provider calls outside that layer MUST NOT be introduced without updating
the abstraction. Rationale: the project supports many providers (Kimi, Ofox, Volc
Engine Seedance, Fish Audio, ElevenLabs, LoomLoom, and others); a uniform interface
keeps configuration, switching, and testing tractable as the provider list grows.

### IV. Video Pipeline Integrity
The video generation pipeline (script → material search → subtitle → BGM → FFmpeg
concat) MUST preserve its modular stage boundaries. Each stage MUST be independently
testable and MUST expose its I/O contract through named types or functions.
`graphify update .` MUST be run after any code change to keep the knowledge graph
current. Rationale: the graph is the primary navigation aid for the codebase;
a stale graph degrades agent and developer orientation on every subsequent task.

### V. Observability and Error Propagation
Structured logging MUST be used for pipeline stages that call external services
(LLM providers, media APIs, FFmpeg). Errors MUST propagate with enough context to
identify the failing stage without requiring source inspection. Silent exception
swallowing is forbidden. Rationale: multi-provider, multi-stage pipelines produce
failure modes that span network, credential, and format boundaries; a log line
without stage context makes diagnosis expensive.

## Additional Constraints

- Python 3.11+ is the minimum supported version; features gated to newer versions
  MUST be documented.
- FFmpeg MUST be invoked via the project's `get_ffmpeg_binary` helper, not through
  hardcoded paths.
- All external API keys MUST be read from configuration (`settings` / environment);
  hardcoding keys in source is forbidden.
- Trello board ARI for the active project (IG Reel Agent backlog):
  `ari:cloud:trello::board/workspace/61518eec263c130f81128e52/6abe2db909db2e4a0eeb2fed`.

## Development Workflow

- Every feature task MUST be preceded by a Trello card lookup (see Principle II).
- After any source-code change, run `graphify update .` to refresh the knowledge
  graph. Do not skip this step because the graph output appears dirty after a hook.
- Run only the test files that cover the changed functionality; do not invoke the
  full test suite as part of a feature PR.
- PR reviews MUST verify that the Trello card's "Done when" checklist is satisfied
  before merge.
- `plan/2026-09-29-ig-reel-agent/plan.md` is the architectural reference for the
  IG Reel Agent epic; consult it before starting any task in that epic.

## Governance

This constitution supersedes all ad-hoc development practices and local
conventions. Amendments require: (1) a written rationale, (2) version
increment per semantic rules, (3) update of `LAST_AMENDED_DATE`, and (4) a
Sync Impact Report as an HTML comment at the top of this file, removed before
commit. All reviews MUST verify compliance with Principles I–V. Complexity
additions MUST be justified in the commit or PR description. Use `AGENTS.md`
for runtime agent guidance; this constitution governs that guidance.

**Version**: 1.0.0 | **Ratified**: 2026-10-07 | **Last Amended**: 2026-10-07
