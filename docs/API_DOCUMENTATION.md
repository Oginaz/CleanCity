# CleanCity API

All JSON endpoints are under `/api/v1/`. JWT access and refresh tokens are issued by `POST /auth/login/`; `POST /auth/refresh/` rotates refresh tokens, and authenticated `POST /auth/logout/` blacklists a supplied refresh token. Public registration accepts only `RESIDENT` and `BUSINESS` roles.

Main resources include `/addresses/`, `/service-areas/`, `/waste-categories/`, `/services/`, `/collection-requests/`, `/teams/`, `/vehicles/`, `/assignments/`, `/invoices/`, `/payments/`, `/notifications/`, and `/complaints/`. Staff can transition a request using `POST /collection-requests/{id}/transition/` with a permitted lifecycle status. Customer querysets are ownership-filtered.

OpenAPI JSON is available at `/api/schema/` and the Swagger UI at `/api/docs/`.
