# Development trajectory

## 2026-12-08 — Backend foundation

Established the custom user model, initial domain model graph, first migrations, JWT/API configuration, ownership-aware endpoints, controlled collection transitions, billing snapshots, and OpenAPI routes. Added initial model/business-rule tests. PostgreSQL remains the default; explicit SQLite is reserved for temporary development and automated tests.

Known follow-up work: expand manager assignment workflows with transactional row locking, add verified M-Pesa callback handling, add richer staff serializers and filtering, and increase API integration coverage.
