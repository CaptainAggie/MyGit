# CPQ Implementation Tasks

This file is an export of the assistant-managed task list for the CPQ feature (including Product Bundles). Keep this file under `docs/` for easy reference.

## Current Tasks

- **1. Create PR for CPQ spec**: Open a PR that adds `.specify/speckit/cpq.md` and constitution updates; request review from ISV/product owners and link relevant stakeholders.
  - Status: not-started

- **2. Create tracked stories from spec**: Convert suggested minimal tasks and bundle stories from the spec into issue tracker tickets with acceptance criteria and estimates (CSV or GitHub Issues).
  - Status: not-started

- **3. Scaffold CPQ service (done)**: Scaffolding for `services/cpq-service/` including models, CRUD, API, and tests (SQLite dev).
  - Status: completed

- **4. Add RBAC & auth guards**: Implement simple RBAC middleware to enforce `isv_admin`, `partner_user`, `approver`, and `support` roles on endpoints.
  - Status: not-started

- **5. Persist Pricebook and entries**: Implement models, CRUD, and API endpoints for `Pricebook` and `PricebookEntry`; enforce pricebook visibility by partner segment.
  - Status: in-progress

- **6. Complete Quote endpoints (MVP)**: Add endpoints for quote lifecycle: create draft, add line items (products & bundles), submit, request approval, approve/reject, generate document.
  - Status: in-progress

- **7. Implement validation & rules engine**: Add server-side validation for min/max qty, allowed_discount_pct, and threshold-based approval rules; return clear validation errors.
  - Status: not-started

- **8. Bundle immutability enforcement & migration path**: Ensure bundle composition is immutable via API/UI; add migration scripts/process for ISVs to version/replace bundles safely.
  - Status: completed

- **9. Document generation & storage**: Implement templating for quote documents (HTML → PDF), store artifacts, and provide download/email endpoints.
  - Status: not-started

- **10. Tests & CI integration**: Add unit and integration tests for bundles, quote validation, approvals, and document generation; wire into CI pipeline to run tests.
  - Status: in-progress

- **11. Operational runbooks and backup tests**: Create runbooks for quote-service incidents and automated backup-restore tests for DB and quote documents.
  - Status: not-started

- **12. Rollout plan & monitoring**: Define canary rollout steps, SLO targets, alerts (approval queue age, doc-generation failures), and telemetry dashboards.
  - Status: not-started

- **13. Write task list into repo file**: Create `docs/cpq-tasks.md` containing the current task list and statuses for team visibility.
  - Status: completed


## Next Suggested Actions

- Open a PR for the CPQ spec and scaffold (task 1).
- Create GitHub Issues from tasks 2, 4, 5, 6, 7, 9, 10, 11, 12.
- Implement RBAC (task 4) before exposing ISV-only endpoints publicly.


## How to run the scaffolded service locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install fastapi uvicorn sqlmodel pytest httpx
$env:PYTHONPATH = "."
uvicorn services/cpq-service/app.main:app --reload --port 8001
```

Open `http://127.0.0.1:8001/docs` for interactive API docs.

---
Generated and written by assistant on 2025-12-04.
