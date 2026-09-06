# Rippling Connector — Auth & Credentials Standard

## Authentication Architecture
- **Mechanism:** HTTP Bearer Token (`Authorization: Bearer <token>`).
- **Token Types:** API Token generated in Rippling App Management or OAuth2 Access Token.
- **Secret Sanitization (B8):** All tokens are stripped from error traces and exception messages.
- **Multi-Tenant Isolation (B9):** Isolated connections stored securely in `ctx.secrets` under `rippling_connections`.
- **Error Classification (B10):** HTTP 429 maps to `RATE_LIMITED`, HTTP 401 maps to `UNAUTHORIZED`, HTTP 403 maps to `FORBIDDEN`.
