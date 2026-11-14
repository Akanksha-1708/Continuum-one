# Screens, routes and API

Design source: Figma file "Continuum One - UI Screens" (10 screens, light theme).

| # | Screen | Route | Main endpoints |
|---|--------|-------|----------------|
| 1 | Login | `/login` | none (demo gate, no real accounts) |
| 2 | Projects | `/` | `GET/POST /api/workspaces`, `GET /api/activity` |
| 3 | Connect sources | `/w/:id/connect` | `POST ingest/github`, `POST ingest/demo`, `POST documents`, `GET /api/ai/status` |
| 4 | Processing | `/w/:id/processing` | `POST analyze`, `GET audit` |
| 5 | Overview | `/w/:id/overview` | `GET /api/workspaces/:id` |
| 6 | Evidence review | `/w/:id/review` | `GET claims`, `PATCH /api/claims/:id` |
| 7 | Handover draft | `/w/:id/handover` | `GET handover`, `POST handover/approve` |
| 8 | Recipient view | `/h/:hid` | `GET /api/handovers/:id`, `POST acknowledge` |
| 9 | Risk radar | `/w/:id/risks` | `GET graph`, `GET /api/workspaces/:id` |
| 10 | History | `/w/:id/history` | `GET handovers`, `GET audit` |