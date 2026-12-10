# CleanCity API

All JSON endpoints are under `/api/v1/`. JWT access and refresh tokens are issued by `POST /auth/login/`; `POST /auth/refresh/` rotates refresh tokens, and authenticated `POST /auth/logout/` blacklists a supplied refresh token. Public registration accepts only `RESIDENT` and `BUSINESS` roles.

Main resources include `/addresses/`, `/service-areas/`, `/waste-categories/`, `/services/`, `/collection-requests/`, `/teams/`, `/vehicles/`, `/assignments/`, `/invoices/`, `/payments/`, `/notifications/`, and `/complaints/`. Staff can transition a request using `POST /collection-requests/{id}/transition/` with a permitted lifecycle status. Customer querysets are ownership-filtered.

Assignment creation (`POST /assignments/`) is restricted to `ADMIN` and `OPS_MANAGER`. It accepts only a `SCHEDULED` request, an active team containing active `COLLECTOR` users, an active vehicle, and a non-overlapping schedule. The authenticated staff user is always recorded as `assigned_by`; clients cannot supply that value. A successful assignment atomically transitions the request to `ASSIGNED` and creates its status-history record. Duplicate requests, invalid resources, ineligible teams, and vehicle or collector schedule conflicts return HTTP 400 validation errors; unauthorized roles return HTTP 403.

OpenAPI JSON is available at `/api/schema/` and the Swagger UI at `/api/docs/`.
