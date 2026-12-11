# CleanCity API

All JSON endpoints are under `/api/v1/`. JWT access and refresh tokens are issued by `POST /auth/login/`; `POST /auth/refresh/` rotates refresh tokens, and authenticated `POST /auth/logout/` blacklists a supplied refresh token. Public registration accepts only `RESIDENT` and `BUSINESS` roles.

Main resources include `/addresses/`, `/service-areas/`, `/waste-categories/`, `/services/`, `/collection-requests/`, `/teams/`, `/vehicles/`, `/assignments/`, `/invoices/`, `/payments/`, `/notifications/`, and `/complaints/`. Staff can transition a request using `POST /collection-requests/{id}/transition/` with a permitted lifecycle status. Customer querysets are ownership-filtered.

Assignment creation (`POST /assignments/`) is restricted to `ADMIN` and `OPS_MANAGER`. It accepts only a `SCHEDULED` request, an active team containing active `COLLECTOR` users, an active vehicle, and a non-overlapping schedule. The authenticated staff user is always recorded as `assigned_by`; clients cannot supply that value. A successful assignment atomically transitions the request to `ASSIGNED` and creates its status-history record. Duplicate requests, invalid resources, ineligible teams, and vehicle or collector schedule conflicts return HTTP 400 validation errors; unauthorized roles return HTTP 403.

Collector work is available under `/collector/assignments/`. Authenticated users with the `COLLECTOR` role can list or retrieve assignments for teams they belong to. `POST /collector/assignments/{id}/start/` performs `ASSIGNED → IN_PROGRESS`, and `POST /collector/assignments/{id}/complete/` performs `IN_PROGRESS → COMPLETED`. Both transitions are transactional, lock the request, and record the collector in status history. Assignments outside the collector's teams are not exposed.

Service areas identify covered cities and are readable by authenticated users only when active; only `ADMIN` and `OPS_MANAGER` can create, update, activate/deactivate, or delete them. Customer addresses are ownership-filtered and contain a label, street address, city and optional instructions. Collection requests require an owned address whose city matches an active configured service area and an active collection service.

Collection request responses include the request's chronological `status_history`, with transition statuses, timestamps and a non-sensitive actor name. Customers only receive their own requests and history; staff access remains role-filtered. Request creation validates future collection time, active services and quantity for quantity-priced services.

Notifications are recipient-filtered. Request submission and successful lifecycle transitions create one linked notification inside the surrounding transaction. Customers can mark their own notification read with `POST /notifications/{id}/read/`; the action is idempotent.

`/collectors/` is restricted to `ADMIN` and `OPS_MANAGER`. It supports collector account creation, search, listing, activation/deactivation, and identification of team membership. Creation always assigns exactly the `COLLECTOR` role and never creates a team.

OpenAPI JSON is available at `/api/schema/` and the Swagger UI at `/api/docs/`.
