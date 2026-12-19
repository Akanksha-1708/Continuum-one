# Continuum One UI Screens

## Status and design basis

All screens in this document are **PLANNED**. This specification is based on
the written screen requirements in Section 11 of the Continuum One master build
prompt. No Figma file has been provided or inspected, so this document does not
claim to reproduce a Figma design. The frontend is not yet implemented.

The application is planned as a light-theme React interface connected to the
backend API. The screen descriptions define user tasks and required information;
they do not claim that routes, endpoints, or interactions already exist.

## Required screens

| # | Screen | Purpose and required content |
|---|---|---|
| 1 | Login and workspace list | Let a user sign in and select or create a workspace. Show the user's available workspaces and their current handover or ingestion state when implemented. |
| 2 | Workspace setup and source connection | Create or configure a workspace. Allow a user to connect one authorized GitHub repository, upload PDF/Markdown/plain-text documents, or load a clearly labeled synthetic fixture. |
| 3 | Ingestion status and source list | Show ingestion progress and connected sources. Provide a way to disconnect a source. Label synthetic fixture data so it cannot be mistaken for project evidence. |
| 4 | Project state | Show work items in a table with derived state, linked pull request and review state, owner information, last activity, and an uncertainty label. Include a timeline of relevant activity. |
| 5 | Conflict inbox | Present both conflicting versions side by side, with source links and timestamps. Provide the context needed for a reviewer to resolve or dismiss a conflict with a reason. |
| 6 | Handover draft review | Present the draft claim by claim. Each claim shows its evidence, an evidence popover or equivalent detail view, uncertainty label, verifier verdict, and reviewer actions to approve, edit, reject, or annotate. |
| 7 | Approval and version history | Show the handover lifecycle and versions. Make the reviewer or lead's explicit approval action clear before sharing. Show when a material evidence change invalidates a prior approval and creates a new version. |
| 8 | Recipient view | Present a handover filtered for the recipient's role and permissions, with available evidence links and an acknowledgment action. Restricted evidence and dependent claims must not be exposed to unauthorized roles. |
| 9 | Audit trail | Show attributable records of relevant workspace, source, conflict, review, approval, delivery, and acknowledgment actions, with timestamps. |
| 10 | Evaluation dashboard | Provide a read-only view of benchmark results. Show `NOT YET MEASURED` where no real run has produced a result, and identify synthetic benchmark data wherever results are displayed. |

## Rules shared across screens

- Display uncertainty labels visibly. Never present inferred or unverified claims
  as established facts.
- When a required fact is unsupported by connected evidence, show the literal
  text `Not found in the connected sources` rather than a generated guess.
- Show whether data is synthetic or demo data wherever it appears.
- Keep permissions enforced by the backend. A screen hiding an item is not a
  substitute for server-side access checks.
- Do not show evaluation numbers until they have been produced by an actual
  evaluation run. Unrun metrics remain `NOT YET MEASURED`.

## Implementation status

The screen requirements are documented; no frontend screens or user flows have
been implemented or tested. Screen implementation remains **PLANNED** until
each feature is built, checked against its acceptance criteria, and validated
with the API.
