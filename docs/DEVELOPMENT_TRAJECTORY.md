# Development trajectory

## 2026-12-08 — Backend foundation

Established the custom user model, initial domain model graph, first migrations, JWT/API configuration, ownership-aware endpoints, controlled collection transitions, billing snapshots, and OpenAPI routes. Added initial model/business-rule tests. PostgreSQL remains the default; explicit SQLite is reserved for temporary development and automated tests.

Assignment creation now uses a transaction, locks the request and scheduling resources during conflict checks, transitions `SCHEDULED` requests through the centralized lifecycle method, and records the actor in status history. PostgreSQL's existing exact vehicle/start unique constraint remains in place; interval conflicts are protected by resource row locks and application validation. A future database-specific exclusion constraint could provide an additional interval-level defense.

Collector-scoped assignment listing and lifecycle actions were added under `/api/v1/collector/assignments/`. Membership filtering is enforced in the queryset, and start/complete actions use locked requests and centralized transitions with collector attribution. The existing collector dashboard now consumes this API.

Service-area write authorization, city-based address coverage validation, active-service request validation, and staff-managed independent collector accounts were added. Customer addresses now use label, street address, city and optional instructions; legacy address text is preserved by migration while legacy service-area records require city configuration before they can provide coverage. Collector creation is fixed to the `COLLECTOR` role; team membership remains a separate operational action.

Stage 3B customer experience work added chronological request history serialization, transactional request lifecycle notifications linked to requests, recipient-scoped notification read actions, quantity validation for quantity-priced services, customer request timeline/detail views, notification navigation, duplicate-submit protection, and a non-live homepage collection journey illustration. Live GPS tracking and external notification integrations remain unimplemented.

Stage 3C account deactivation now increments a per-user authentication version, includes it in newly issued SimpleJWT tokens, validates it for access and refresh requests, and blacklists all outstanding refresh tokens within the account update transaction. Reactivation does not restore old tokens; new login is required. Migration `accounts.0003_user_auth_version` adds the version field with a safe default of 1.

Known follow-up work: add verified M-Pesa callback handling, add richer staff serializers and filtering, and increase API integration coverage.
