# Project Constitution — Minimal SaaS Practices

Purpose: Capture the bare minimum operational, security, and governance practices required to run this product as a reliable, maintainable SaaS offering.

## Core Principles

- **Customer-First**: Prioritize data safety, uptime, and clear communication for customers.
- **Secure by Default**: Defaults favor security and privacy; opt-in requires justification.
- **Observable & Recoverable**: Systems must be instrumented and recoverable with documented runbooks.
- **Automate Deployments**: Use CI/CD for all production changes and require automated tests for gatekeeping.
- **Clear Ownership**: Every service and component has an owner and an on-call rota.

## Minimal SaaS Practices

- **Security & Privacy**:
	- Encrypt data in transit (TLS) and at rest where applicable.
	- Store and access secrets via a secrets manager; do not commit secrets to source control.
	- Apply least-privilege access for services and human accounts.
	- Maintain a security incident process and notify affected customers per policy.

- **Availability & Reliability**:
	- Define an availability target (e.g., 99.9%) and monitor it.
	- Use health checks and automated restarts; design for graceful degradation.
	- Run regular backups for customer data and verify restores periodically.

- **Observability & Monitoring**:
	- Emit structured logs, metrics, and traces for key flows (auth, billing, API errors).
	- Alert on SLO/SLA breaches, error-rate spikes, latency regressions, and failed backups.
	- Retain logs/metrics for a documented retention period sufficient for debugging and audits.

- **CI/CD & Deployments**:
	- All changes go through PRs with automated unit and integration tests.
	- Use automated pipelines for build → test → deploy with environment promotion (staging → canary → prod).
	- Support safe rollbacks and have a documented rollback procedure.

- **Data Portability & Export**:
	- Provide an export mechanism for customer data in a standard format (JSON/CSV) upon request.
	- Document retention, deletion, and disposal policies.

- **Compliance & Legal**:
	- Maintain a minimal mapping of applicable regulations (e.g., GDPR, CCPA) and responsible contacts.
	- Keep records of data processing and consent where required.

- **Incident Response & Support**:
	- Define an incident severity matrix and notification rules.
	- Maintain runbooks for common incidents; on-call engineers must be able to follow them.
	- Communicate incidents to customers transparently with status pages and postmortems for sev1/2 incidents.

- **Billing & Metrics**:
	- Track business-critical metrics (MAU, ARR, churn) and system metrics that affect them.
	- Ensure billing-related actions are auditable and reversible where possible.

- **Change Management & Reviews**:
	- Require code review and at least one approver for production-impacting changes.
	- Major architectural or data-model changes require a migration plan and rollback strategy.

- **Ownership & Review Cadence**:
	- Assign owners for services, infra, security, and compliance.
	- Review this constitution at least annually or after major incidents.

## Governance

- Amendments: Changes to this document must be proposed in a PR, reviewed by owners, and ratified by stakeholders.
- Compliance: PRs that affect security, data, or availability must reference relevant sections and include testing or mitigation steps.

**Version**: 0.1 | **Ratified**: [TBD] | **Last Amended**: [TBD]

Notes: This file intentionally keeps recommendations minimal and actionable; teams should expand runbooks and policies under `docs/` as needed.
