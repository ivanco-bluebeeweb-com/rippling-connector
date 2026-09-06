# Rippling Connector — Preparation

## Product Scope
Build a comprehensive Imperal connector for **Rippling** (C28. Payroll & Benefits Administration). The integration connects directly to the official **Rippling Platform REST API** (`https://api.rippling.com`), providing workforce management across employees, departments, teams, work locations, and leave requests.

## Official API Specifications
- **API Version:** Rippling Platform API (Base API) v1
- **Base URL:** `https://api.rippling.com`
- **Core Endpoints:**
  - `GET /platform/api/me` — verify token privileges and account context
  - `GET /platform/api/companies` — accessible legal entities
  - `GET /platform/api/employees` — list active workers
  - `GET /platform/api/employees/include_terminated` — list workers including terminated
  - `GET /platform/api/employees/{id}` — worker details
  - `GET /platform/api/departments` — organization departments
  - `GET /platform/api/teams` — workforce teams
  - `GET /platform/api/work_locations` — offices and remote locations
  - `GET /platform/api/leave_requests` — PTO and leave requests
  - `POST /platform/api/leave_requests/process` — approve or reject leave
- **Authentication Model:** Bearer Token via `Authorization: Bearer <api_token>`
- **Mandatory Requirements:**
  - Strict error classification: HTTP 429 rate limits, HTTP 401/403 differentiation (Standard B8/B10).
  - Sanitization of Bearer tokens in error traces (Standard B8).
  - Multi-tenant connection tracking via `connection_id` (Standard B9).

## Delivery Gates
1. [x] Official API discovery completed with Rippling Platform OpenAPI 3.2.0.
2. [x] Platform endpoints and Bearer auth verified.
3. [x] Five mandatory specification documents authored.
4. [x] Client implemented with B8-B10 compliance, secret redaction, and 429/401 classification.
5. [x] Panel sidebar implemented conforming to UI_INTERFACE_STANDARD.md.
6. [x] Action prices calibrated per PRICING_POLICY.md.
