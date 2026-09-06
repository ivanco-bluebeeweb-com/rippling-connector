# Rippling Connector — Connector Discovery

## Official API Landscape
Rippling exposes a unified Platform REST API at `https://api.rippling.com`:
- **Identity & Context:** `GET /platform/api/me` returns current user and company context.
- **Workers:** `GET /platform/api/employees` supports `limit` and `offset` pagination.
- **Organization Structure:** `GET /platform/api/departments`, `GET /platform/api/teams`, `GET /platform/api/work_locations`.
- **Leave Management:** `GET /platform/api/leave_requests`, `POST /platform/api/leave_requests`, `POST /platform/api/leave_requests/process` (APPROVE/REJECT).
- **Rate Limits & Auth:** Rate limits return HTTP 429 with `Retry-After`. Invalid tokens return HTTP 401.
