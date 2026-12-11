# CleanCity database design

The backend uses a custom email-based `accounts.User` as the root identity. Roles are stored as a constrained application-level list (`ADMIN`, `OPS_MANAGER`, `RESIDENT`, `BUSINESS`, `COLLECTOR`) so one account may hold multiple roles. Customer-owned `locations.Address` records contain a label, street address, city and optional collection instructions. `locations.ServiceArea` records configure active covered cities.

`waste.Service` and `WasteCategory` define available work. `collection_management.CollectionRequest` owns the lifecycle and `StatusHistory` records every controlled transition with actor and timestamp. `operations.Assignment` links a request to an internal team and vehicle. Billing preserves immutable invoice lines and pricing snapshots; `Payment.provider_reference` is unique for idempotency.

The first migrations are initial migrations for each project app. PostgreSQL is the default database. SQLite is available only when `CLEANCITY_USE_SQLITE=true` is explicitly set for temporary development and tests.
