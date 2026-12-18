# Continuum One Architecture

## Status and scope

This document describes the intended architecture from the Continuum One master
build prompt and records the existing repository as verified so far. The initial
workspace inspection found no project checkout. The user then identified the
existing repository, `Akanksha-1708/Continuum-one`, and the local workspace was
connected to its `main` branch. No new GitHub repository was created and no
remote content was changed.

The existing repository contains early backend setup and SQLAlchemy models for
workspaces, sources, claims, and evidence. A syntax check and an in-memory
SQLite schema smoke check succeeded for those files. This does not establish a
working API or end-to-end product. The repository has no app entry point,
frontend, migrations, project tests, or reported CI checks. This architecture
document is a new local, uncommitted file; it is not present in the current
remote commit.

All components below are **PLANNED** unless a later feature is implemented,
inspected, and shown to meet its acceptance checks. No benchmark result, model
output, or performance figure is available yet.

## System at a glance

Continuum One has two connected but distinct parts:

1. A handover product that turns authorized project sources into evidence-linked
   project state, surfaces disagreement, and supports human-reviewed handovers.
2. A reproducible evaluation harness that measures the state reconstruction and
   handover pipeline against generated cases with known gold labels.

The intended product flow is:

```mermaid
flowchart LR
  GH[Read-only GitHub source] --> ING[Ingestion and normalization]
  DOC[Uploaded PDF / MD / TXT] --> ING
  FIX[Synthetic fixture source] --> ING
  ING --> EV[Evidence records and text chunks]
  EV --> DB[(SQLite via SQLAlchemy)]
  EV --> IDX[Local vector index]
  DB --> EX[Deterministic extraction and linking]
  IDX --> EX
  EX --> STATE[Status engine and conflict detector]
  STATE --> DRAFT[Structured handover draft]
  DRAFT --> VERIFY[Claim verifier and abstention]
  VERIFY --> REVIEW[Human review and approval]
  REVIEW --> RECIP[Permission-filtered recipient view]
  REVIEW --> AUDIT[Audit and version history]
```

The evaluation flow is separate from production handover data:

```mermaid
flowchart LR
  GEN[Template-driven case generator] --> CASES[Versioned dev and test cases]
  CASES --> SYS[B0 / B1 / B2 / full / ablations]
  SYS --> SCORES[Per-case scoring and metrics]
  SCORES --> OUT[Raw outputs, metrics.csv, tables.md, run config]
```

Generated benchmark data is synthetic. Its gold labels are assigned by
construction, not by an LLM. Any published result must come from an actual run
and must state this synthetic-data limitation. Until a metric has been run, it
must be reported as `NOT YET MEASURED`.

## Product components and responsibilities

Every component in this section is **PLANNED**.

| Component | Responsibility |
|---|---|
| React web application | Workspace setup, source connection, ingestion status, project state, conflict review, handover review, approval, recipient view, audit trail, and read-only evaluation results. Display uncertainty and synthetic/demo status clearly. |
| FastAPI API | Typed HTTP boundary for authentication, workspaces, source ingestion, state and conflict queries, handover generation and review, recipient delivery, audit, health, and read-only evaluation results. OpenAPI output must describe the actual routes and schemas. |
| Ingestion adapters | Accept one authorized read-only GitHub repository, uploaded PDF/Markdown/plain-text documents, and synthetic fixtures. Normalize source-specific records into a shared evidence representation. |
| Normalization and redaction | Preserve source identity, timestamps, links, structured fields, text, content hashes, and exact text offsets. Redact likely secrets and obvious personal data before storage and before any LLM request. |
| Relational data layer | Store users, workspaces, memberships, sources, evidence, chunks, work items, claims, conflicts, handovers, handover claims, and audit entries. Start with SQLite using SQLAlchemy 2.x and migrations; use portable SQLAlchemy patterns so PostgreSQL can be considered later without claiming it is configured. |
| Local retrieval layer | Keep embeddings and vector search local using sentence-transformers and ChromaDB. Apply workspace and visibility metadata filters before similarity search. Retrieval supports prose interpretation; it does not decide permissions or authoritative workflow state. |
| Deterministic extraction and status engine | Extract explicit references and links where possible, read system-of-record facts, derive work-item states, and attach evidence IDs to each result. Do not infer an unresolved link or treat commit authorship as ownership. |
| Conflict detector | Apply the documented conflict taxonomy. Flag incompatible sources for review; timestamps alone never resolve a conflict. Displayed system-of-record status may follow a configured precedence rule while the conflict remains open. |
| LLM pipeline | Interpret prose, extract quote-backed claims and rationale, help with selected linking and conflict checks, draft a fixed-schema handover, and verify claims against cited evidence. Every response is schema-validated; invalid quotes are rejected. LLM output is not authoritative for permissions or structured workflow facts. |
| Review and workflow layer | Track draft, needs-review, approved, rejected, and superseded handovers; support claim-level reviewer actions and justified conflict resolution or dismissal. Evidence changes that materially affect an approved handover invalidate approval and create a new version. |
| RBAC and recipient filtering | Enforce workspace membership and role checks server-side. Generate at lead scope, then remove claims dependent on restricted evidence for recipients lacking access. Record review and delivery actions in the audit log. |
| Evaluation results view | Present generated benchmark results read-only and show `NOT YET MEASURED` where no real result exists. Clearly identify synthetic data. |

## Data flow and trust boundaries

1. **Source authorization.** A user adds a fixture, uploads a supported document,
   or authorizes a read-only GitHub source. GitHub access is limited to the
   selected repository and read operations. Disconnecting a source removes its
   cached evidence as specified by the product requirements.
2. **Ingestion.** Adapters fetch or read source material, handle pagination and
   rate limits where relevant, and pass records through normalization. Source
   text is untrusted input. Redaction runs before persisted content is made
   available for analysis.
3. **Evidence storage.** Normalized evidence records retain source references,
   structured fields, timestamps, visibility, hashes, and text. Chunks preserve
   exact start/end offsets so later quote checks can locate the original text.
4. **Retrieval and analysis.** Structured system-of-record facts feed
   deterministic rules. Prose claims are extracted with exact quotes and
   code-computed offsets. Entity linking prefers explicit references, then a
   configured similarity threshold, then an LLM tie-break; below threshold the
   mention remains unlinked. Restricted evidence is filtered before retrieval,
   prompting, and display for roles without access.
5. **State and conflicts.** Deterministic rules derive the current work state
   and evidence basis. The conflict detector compares that state with claims and
   other sources. A conflict stays visible until a reviewer resolves or
   dismisses it with a justification; no automatic “newer wins” policy is used.
6. **Draft, verification, and review.** The handover generator receives only
   structured project state, conflicts, claims, and allowed evidence snippets.
   Each important draft claim carries evidence IDs and an uncertainty label.
   A separate verifier checks cited support. Missing evidence produces the
   literal `Not found in the connected sources`; it is not filled with a guess.
   Sharing requires explicit approval by a lead or reviewer.
7. **Recipient delivery.** The recipient view is computed with server-side role
   and evidence-visibility filtering. Claims that depend on restricted records
   are excluded for unauthorized roles. Acknowledgment and material lifecycle
   changes are recorded for audit and version history.

### Trust rules

- All repository content, uploaded text, comments, and notes are untrusted data,
  including text that resembles instructions. Such text is delimited as data in
  model prompts; it cannot change system instructions or authorize tools.
- Authentication, workspace membership, visibility filtering, and role policy
  are enforced in server code, never delegated to a prompt or model response.
- Structured issue/PR status, merge state, review state, assignee, labels, and
  timestamps are handled as system-of-record facts by deterministic code.
- Model output is untrusted until it passes schema validation and applicable
  quote/evidence checks. Provider failures and quota exhaustion fail loudly;
  they do not silently produce fabricated output. A clearly labeled rules-only
  mode may be offered.
- Secrets are read from environment variables or a git-ignored `.env` file and
  must not be printed or logged. Demo inputs are synthetic fixtures or public
  sources; confidential data is out of scope.
- The LLM provider is planned as a configurable abstraction: Gemini free tier,
  optional local Ollama, and a deterministic mock for tests. Before implementing
  the Gemini adapter, verify current official model names and free-tier limits.
  Provider, model, and temperature are configuration, not hard-coded values.

## Technology choices

These are master-prompt choices and are **PLANNED**, not installed or verified
in the current workspace.

| Area | Planned technology | Reason and boundary |
|---|---|---|
| Backend | Python 3.11+, FastAPI, Pydantic v2, `httpx` | Typed API and source-client boundary; API schemas remain explicit. |
| Persistence | SQLAlchemy 2.x, Alembic, SQLite initially | Relational records and migrations with portable SQLAlchemy usage. PostgreSQL is not assumed or configured. |
| Document handling | `pypdf` or `pdfplumber`, plus Markdown/plain-text readers | Extract uploaded text while preserving source identity and offsets where possible. |
| Local semantic retrieval | `sentence-transformers` and ChromaDB | Local embeddings and vector search; metadata permissions are applied before search. |
| LLM orchestration | Provider interface, Gemini free tier, optional Ollama, deterministic mock; LangGraph for explicit pipeline/checkpoint flow | Keep deterministic functions separate from model calls; cache responses by provider/model/prompt hash and log call/token metadata without secrets. |
| Frontend | React, Vite, TypeScript, Tailwind CSS, React Router, TanStack Query | Typed light-theme web interface connected to the API. No Figma file is assumed; screen requirements in the master prompt are the design basis unless access is explicitly provided and approved. |
| Quality tooling | `pytest`, `ruff`, Makefile targets | Unit and integration checks for logic, API boundaries, security filters, and evaluation metrics. |
| Evaluation | Python scripts, JSON benchmark cases, CSV/Markdown outputs | Reproducible system comparison and paper-ready tables from recorded runs. |

## Research evaluation architecture

The evaluation harness is **PLANNED** and is kept logically separate from
product runtime data. Its cases use a versioned JSON schema containing
GitHub-shaped fixtures, documents, notes, restricted IDs, injection examples,
and gold labels. A template-driven generator varies names, dates, components,
and wording while keeping gold labels correct by construction. The held-out
test split is content-hashed and is not used for prompt or threshold tuning.

The harness compares systems on the same inputs and, where an LLM is used, the
same configured model and temperature:

- **B0:** plain LLM summarizer over concatenated sources, with documented
  truncation.
- **B1:** retrieval-augmented summarizer using chunking, embeddings, and top-k
  retrieval.
- **B2:** deterministic rules-only baseline.
- **Full:** complete evidence-linked, conflict-aware pipeline.
- **Ablations:** remove verifier, conflict detector, deterministic status rules,
  or abstention one at a time.

Free-text baselines answer the same fixed structured questionnaire as the other
systems. The runner records raw outputs, per-case scores, `metrics.csv`,
`tables.md`, configuration, model, date, run seed, cache activity, and test-split
hash. Repeated runs report mean and standard deviation; applicable comparisons
use bootstrap confidence intervals and paired tests. Hosted-model
non-determinism is documented.

Planned metrics include work-item status accuracy; conflict precision, recall,
and F1 overall and by T1–T7; false-positive rate on controls; silent-resolution
rate; evidence coverage and precision; unsupported-claim rate; abstention
quality; handover completeness; permission correctness; injection robustness;
and cost/latency. Metrics must be unit-tested on toy data. Evidence precision
and unsupported-claim scoring include manually checked samples where the
specification requires them. No metric is populated with an estimate or an
invented result.

Synthetic cases cannot establish performance on real repositories by
themselves. That limitation must accompany reported results. Optional real-data
annotations require human labels and documented guidelines; the system must
not invent gold labels for real projects. Optional user-study results require
real participants and responses.

## Planned repository boundaries

The intended repository separates responsibilities so tests and changes can be
reviewed feature by feature:

- `backend/app/api/` — HTTP routers and request/response schemas.
- `backend/app/core/` — configuration, security helpers, and logging.
- `backend/app/db/` — SQLAlchemy models, session management, and migrations.
- `backend/app/ingestion/` — GitHub, fixture, and document adapters; normalization and redaction.
- `backend/app/extraction/` — deterministic references, claims, links, and rationale extraction.
- `backend/app/state/` — status engine, conflict rules, and display precedence.
- `backend/app/handover/` — template, generation, verification, and abstention.
- `backend/app/llm/` — provider adapters, schemas, cache, and prompts.
- `backend/app/rbac/` — roles, policies, and evidence filters.
- `backend/app/workflows/` — stateful orchestration and human-review checkpoint.
- `backend/tests/` — unit and integration checks alongside feature development.
- `frontend/` — React application and screen components.
- `eval/benchmark/`, `eval/systems/`, `eval/metrics/` — cases and generator, compared systems, and metric implementations.
- `eval/results/` — run outputs; raw artifacts are git-ignored while appropriate summaries are retained.
- `docs/` — architecture, UI basis, implementation status, progress, paper plan, and validity notes.

Only files needed for the currently approved feature should be created. This
layout is a target boundary, not a request to scaffold all directories now.

## Phase alignment and current status

The intended build order follows the master prompt:

0. Workspace verification, architecture/UI/status/progress documentation, and
   individually approved tooling and application foundations.
1. Data model, migrations, ingestion adapters, normalization, and redaction.
2. Deterministic status reconstruction and initial conflict rules.
3. Benchmark generator, gold labels, metrics, and B2 baseline.
4. LLM providers, extraction, linking, rationale, assisted rules, drafting,
   verification, and abstention.
5. Baselines, ablations, dev tuning, frozen test run, and real result tables.
6. Human review, RBAC, recipient filtering, audit, and versioning.
7. Frontend screens wired to the API and the end-to-end demo path.
8. Hardening, reproducibility documentation, threats to validity, and optional
   free deployment guidance.

**Current verified status:** the existing backend database foundation is
**PARTIAL**: `backend/app/db.py` and `backend/app/models.py` define the engine,
session dependency, and four mapped tables (`workspaces`, `sources`, `claims`,
and `evidence`). Python syntax parsing and creating those tables on an
in-memory SQLite engine both succeeded. There are no automated project tests,
so these files do not meet acceptance criteria for an implemented data-model
feature. API routes and app startup, migrations, ingestion, status/conflict
logic, LLM pipeline, RBAC, frontend, benchmark, evaluation results, and
deployment remain **PLANNED**. The README, environment template, and screen map
exist but have not been verified against phase acceptance criteria. No
end-to-end implementation checks or benchmark results are available.
