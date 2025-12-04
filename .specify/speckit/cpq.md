# CPQ (Configure, Price, Quote) — Feature Spec (Partner-sourced deals)

Purpose: Provide a concise, implementable spec for a CPQ feature built on top of the existing PRM platform. The CPQ supports ISVs creating products and pricebooks for partner segments, partners creating quotes (product selection + pricing), and generating quote documents for end buyers.

Scope
- Bounded scope (minimal viable): product catalog, pricebooks per partner segment, quote builder for partners, quote constraints & approvals, quote document generation (PDF/HTML), basic lifecycle tracking, audit logs, export/portability.
- Out of scope for MVP: complex bundling engines, advanced contract negotiation workflows, full contract lifecycle management beyond quote->order integration (except integration hooks).

Actors
- ISV Admin: Creates products and pricebooks, sets constraints and pricebook availability per partner segment.
- Partner User: Creates and edits quotes for customers; selects pricebook, sets price adjustments within constraints; initiates approvals and generates documents.
- Buyer: Receives quote document; not a direct system actor for creation but part of the flow (quote view/download).
- On-call / Support: Reviews audit logs, helps with quote/billing issues.

Key Concepts & Data Model (minimal)
- Product
  - id, sku, name, description, base_price, sku_attributes (json)
 - ProductBundle
  - id, sku, name, description, base_price, owner_isv_id, visibility (partner_segments)
  - composition: list of { product_id, quantity, immutable: true }
  - bundle_level_attributes (json) — used for display only; composition is not editable by partners
- Pricebook
  - id, name, currency, effective_from, effective_to, owner_isv_id, visibility (partner_segments)
- PricebookEntry
  - id, pricebook_id, product_id, list_price, allowed_discount_pct, min_qty, max_qty
- PartnerSegment
  - id, name, description
- Quote
  - id, partner_id, created_by, status (draft/submitted/approved/sent/won/lost), currency, total_amount, created_at, updated_at
- QuoteLineItem
  - id, quote_id, product_id, quantity, unit_price, line_total, discount_pct, custom_fields
- ConstraintRule (optional simple DSL)
  - id, scope (pricebook|product|quote), rule_type (min_qty|max_discount|approval_required), params
- QuoteDocument
  - id, quote_id, generated_by, format (pdf/html), url/blob_ref, generated_at
- AuditLog
  - id, entity_type, entity_id, action, user_id, timestamp, details (json)

Primary Flows
1. ISV Setup (admin)
   - Create Product(s) with base info.
   - Create Pricebook(s) targeting partner segments; add PricebookEntries (list_price, allowed_discount, qty limits).
   - Define constraint rules (e.g., "discount > 25% requires approval", "min quantity 10").

2. Partner Quote Creation
   - Partner selects target pricebook (defaults to segment pricebook); selects products and quantities.
   - System validates line items against PricebookEntry constraints (min/max qty, allowed_discount_pct).
   - Partner may apply permitted discounts/pricing adjustments; if adjustments violate constraints, system blocks or sets status "requires approval".
   - Quote saved as `draft`. Partner can `submit` which triggers approval rules.
   - If approvals required, add to approval queue for ISV/Approver role; upon approval, status -> `approved` and Partner can `send` the quote document to buyer.

3. Document Generation & Delivery
   - Partner clicks `Generate Document` -> system composes quote document (configurable template), persists `QuoteDocument` and returns download link or email option.

4. Lifecycle & Integrations
   - Quote statuses: draft -> submitted -> (approved|rejected) -> sent -> won|lost
   - Integration hooks: on `approved`/`won` emit events to billing/CRM: `quote.approved`, `quote.won` with payload.
   - Periodic cleanup/archival for old drafts per policy.

APIs (suggested minimal REST endpoints)
- Products
  - GET /api/v1/products
  - POST /api/v1/products
  - GET /api/v1/products/{id}
- Pricebooks
  - GET /api/v1/pricebooks
  - POST /api/v1/pricebooks
  - POST /api/v1/pricebooks/{id}/entries
 - Product Bundles
  - GET /api/v1/product-bundles
  - POST /api/v1/product-bundles   (ISV only)
  - GET /api/v1/product-bundles/{id}
  - PATCH /api/v1/product-bundles/{id}  (ISV only; only owner ISV can update metadata, NOT composition without migration)
- Quotes
  - POST /api/v1/partners/{partnerId}/quotes  (create draft)
  - GET /api/v1/partners/{partnerId}/quotes/{quoteId}
  - PATCH /api/v1/partners/{partnerId}/quotes/{quoteId} (edit, add lines)
  - POST /api/v1/partners/{partnerId}/quotes/{quoteId}/submit
  - POST /api/v1/partners/{partnerId}/quotes/{quoteId}/approve
  - POST /api/v1/partners/{partnerId}/quotes/{quoteId}/generate-document  -> returns `QuoteDocument`
  - POST /api/v1/partners/{partnerId}/quotes/{quoteId}/send  (email/download link)
- Admin / Constraints
  - POST /api/v1/pricebooks/{id}/constraints
  - GET /api/v1/constraints

Notes on Bundles & Pricing API behavior:
- Bundles are treated as first-class products for quoting: a bundle appears in product lists and pricebooks as an item with its own `base_price` and `pricebook` entries.
- Bundle composition (the list of underlying products) is immutable for partners: only the creating ISV (or migration scripts) may change composition and such changes should be treated as breaking (require migration/versioning).
- Pricebook entries may reference `product_id` that points to a `ProductBundle`.

Validation & Rules Engine (minimal)
- Implement a small rule evaluator for common checks:
  - discount <= allowed_discount_pct
  - min_qty <= quantity <= max_qty
  - total_amount thresholds => approval required
- Rules can be stored as entries with simple params rather than a full DSL for MVP.

UI / UX (minimal screens)
- ISV Admin Portal
  - Product list / editor
  - Pricebook management (assign to partner segments, add entries)
  - Constraint rules editor
  - Approvals dashboard
- Partner Portal
  - Quote builder (search products -> add lines -> edit qty/price within constraints)
  - Quote list (filter by status)
  - Generate / send document
  - Request approvals / view approval status
 - Bundles in UI
   - ISV Admin Portal: `Bundle Manager` where ISV creates a Product Bundle by selecting existing products and quantities; composition UI is ISV-only and shows non-editable preview to partners.
   - Product/Pricebook browser: Bundles appear alongside regular products; selecting a bundle adds a single quote line representing the bundle.
   - Partner Quote Builder: Bundles are read-only in composition — partners may set quantity and apply allowed discounts (subject to PricebookEntry constraints), but cannot add/remove bundle components.
   - Bundle detail view shows composition, component SKUs, and per-component visibility (for information only).
- Quote Document Template
  - Minimal template supporting logo, buyer info, line items, totals, terms.

Security & Access Control
- RBAC: `isv_admin`, `partner_user`, `approver`, `support` roles. Ensure endpoints enforce scope (partners can only CRUD their partner's quotes unless delegated).
- Secrets & PII: Secure storage for any PII, avoid storing payment data in quotes; provide pointers to billing integration.
- Audit trail: Every change to Quote or Pricebook must create an `AuditLog` entry.

Non-functional Requirements (minimal)
- Availability: Core quote creation should be highly available; target SLO TBD (e.g., 99.9%).
- Performance: Quote building UX should respond < 500ms for product catalog queries under normal load.
- Scalability: Pricebook and quote reads should be cacheable; invalidations on updates.
- Retention: Audit logs and quote documents retention policy to be defined (e.g., logs 90 days, docs 1 year).

Acceptance Criteria (MVP)
- ISV Admin can create products and pricebooks with entries.
- Partner can create a draft quote, add products from pricebook, apply allowed discounts, and save.
- System enforces min/max qty and max discount rules; blocks or marks quotes as `requires approval` appropriately.
- Partner can submit quote, request approval, and ISV approver can approve/reject.
- Partner can generate a quote document and obtain a downloadable PDF/HTML.
- Basic audit logs exist for create/update/approve actions.
- Events emitted on `approved` and `won` for downstream integration.
 - ISV can create a `Product Bundle` composed of multiple existing products; bundle composition saved and visible to partners.
 - Bundles appear in pricebooks and can be selected as single line-items in quotes.
 - Partners cannot modify bundle composition; any attempt to alter components is disallowed by the UI/API and audited.
 - Bundles can have their own pricebook entries (list_price, allowed_discount_pct) independent of component prices.

Telemetry & Metrics (minimal)
- Track: number of quotes created, submitted, approved, sent, won; average quote value; time-to-approval; errors in document generation.
- Alert on: failed document generation rate > threshold, approval queue age > threshold.

Implementation Roadmap (first iterations)
1. Data model + migrations (Product, Pricebook, PricebookEntry, Quote, QuoteLineItem, AuditLog)
2. Admin APIs (Products, Pricebooks, constraints) + simple UI pages
3. Partner quote APIs + quote builder UI (draft + validation)
4. Approvals flow + simple approval UI
5. Document generation (templating -> PDF), storage, and download/email
6. Events integration (webhooks or messaging) and basic telemetry

Suggested Minimal Tasks / Stories (examples)
- Story: As an ISV admin I can create a pricebook with entries for the `preferred` partner segment.
- Story: As a partner user I can create a quote draft and add 3 products from my assigned pricebook.
- Story: As a partner user I cannot apply a discount greater than the allowed discount on a pricebook entry.
- Story: As an approver I can approve a quote that required approval and the partner receives a notification.
 - Story: As an ISV admin I can create a Product Bundle by selecting multiple existing products and defining quantities; bundle composition is saved and visible to partners.
 - Story: As a partner user I can add a Product Bundle to a quote as a single line item and set quantity/allowed discount but cannot edit the bundle's components.
 - Story: As an ISV admin I can create a pricebook entry for a Product Bundle with its own list price and allowed discount.
 - Story: As a support user I can view an audit trail showing that a partner attempted to edit a bundle composition and the system blocked the change.

Operational Considerations
- Backups: Quote documents and core DB must be included in backups; periodic restore tests.
- On-call runbooks: Basic steps for quote-service restart, restore, and document generation troubleshooting.
- Compliance: Expose data export for customer data (quote-level) in JSON/CSV.

Next steps I can take for you
- Create a PR with this spec file added to the repo.
- Scaffold story tickets (JIRA/GitHub Issues) from the "Suggested Minimal Tasks" list.
- Generate a basic OpenAPI spec for the APIs above.
- Scaffold DB migration SQL or ORM models for the minimal data model.


---

Generated: minimal CPQ spec for partner-sourced deals.
