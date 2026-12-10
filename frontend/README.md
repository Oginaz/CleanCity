# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.
# CleanCity frontend

React/Vite frontend for the CleanCity waste collection platform.

## Run locally

```bash
npm install
npm run dev
```

The client uses `http://127.0.0.1:8000/api/v1` by default. To point it at another backend, create `frontend/.env` with:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Available routes are `/`, `/login`, `/register`, and the protected customer portal routes `/dashboard`, `/dashboard/requests`, `/dashboard/requests/new`, `/dashboard/addresses`, `/dashboard/notifications`, and `/dashboard/profile`. Operations managers and administrators also have access to `/operations`, `/operations/requests`, `/operations/teams`, `/operations/vehicles`, `/operations/assignments`, `/operations/analytics`, and `/operations/profile`. Authentication uses the backend JWT endpoints and stores only the access and refresh tokens required for the session in browser local storage; no credentials are logged.

The portal connects to authenticated services, addresses, collection requests, notifications, current-user, and profile endpoints. The operations workspace connects to teams, vehicles, assignments, request transitions, and analytics summary endpoints. Assignment creation does not change request status because the current backend does not perform that transition; the UI leaves the request status authoritative. Payments and M-Pesa functionality are not exposed.

## Stage 2C backend gaps

- No collector-scoped assignment endpoint exists. The collector interface therefore does not fetch or filter staff assignments in the browser.
- Collection status transitions are restricted to operations managers and administrators; collector action controls are not simulated.
- No admin user list, search, role-management, activation, or deactivation API exists.
- Services and waste categories are currently read-only.
- Service areas support CRUD, but their backend permission is `IsAuthenticated` rather than admin-only. The frontend protects the management UI while this backend authorization gap remains.
- Invoice and payment querysets are customer-scoped, so the admin billing view shows only records returned for the authenticated account rather than company-wide totals.

## Checks

```bash
npm run lint
npm run build
```
