# Development trajectory

## 2026-12-08 — Backend foundation

Established the custom user model, initial domain model graph, first migrations, JWT/API configuration, ownership-aware endpoints, controlled collection transitions, billing snapshots, and OpenAPI routes. Added initial model/business-rule tests. PostgreSQL remains the default; explicit SQLite is reserved for temporary development and automated tests.

Assignment creation now uses a transaction, locks the request and scheduling resources during conflict checks, transitions `SCHEDULED` requests through the centralized lifecycle method, and records the actor in status history. PostgreSQL's existing exact vehicle/start unique constraint remains in place; interval conflicts are protected by resource row locks and application validation. A future database-specific exclusion constraint could provide an additional interval-level defense.

Known follow-up work: add verified M-Pesa callback handling, add richer staff serializers and filtering, and increase API integration coverage.
