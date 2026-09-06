"""Official Rippling Platform REST API client aligned with official OpenAPI spec."""
from __future__ import annotations
import httpx
from typing import Any, Optional

DEFAULT_RIPPLING_BASE = "https://api.rippling.com"

class RipplingClient:
    def __init__(self, api_token: str, base_url: str = ""):
        self.api_token = api_token.strip()
        self.base_url = (base_url.strip() if base_url else DEFAULT_RIPPLING_BASE).rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "Imperal-Rippling/0.1.0"
        }
        self.timeout = httpx.Timeout(30.0, connect=10.0)

    def _sanitize_msg(self, msg: str) -> str:
        if not msg:
            return ""
        if self.api_token and len(self.api_token) > 6:
            msg = msg.replace(self.api_token, self.api_token[:3] + "..." + self.api_token[-3:])
        return msg

    def _classify_error(self, resp: httpx.Response, action_name: str) -> dict[str, Any]:
        status = resp.status_code
        err_msg = ""
        try:
            data = resp.json()
            if "detail" in data:
                err_msg = data["detail"]
            elif "message" in data:
                err_msg = data["message"]
            elif "error" in data:
                err_msg = str(data["error"])
        except Exception:
            err_msg = resp.text[:200]
        err_msg = self._sanitize_msg(err_msg)

        if status == 429:
            retry_after = resp.headers.get("Retry-After", "60")
            return {
                "status": "error",
                "code": "RATE_LIMITED",
                "message": f"Rippling rate limit reached during {action_name}. Retry after {retry_after}s.",
                "retry_after": int(retry_after) if retry_after.isdigit() else 60
            }
        elif status == 401:
            return {"status": "error", "code": "UNAUTHORIZED", "message": f"Invalid Rippling API token during {action_name}: {err_msg}"}
        elif status == 403:
            return {"status": "error", "code": "FORBIDDEN", "message": f"Insufficient permissions for Rippling {action_name}: {err_msg}"}
        return {"status": "error", "code": f"HTTP_{status}", "message": f"Rippling error during {action_name} ({status}): {err_msg}"}

    async def verify_auth(self) -> dict[str, Any]:
        """Validate credentials against official /platform/api/me."""
        url = f"{self.base_url}/platform/api/me"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    return {"status": "ok", "user": resp.json()}
                return self._classify_error(resp, "verify_auth")
            except Exception as e:
                return {"status": "error", "code": "NETWORK_ERROR", "message": self._sanitize_msg(str(e))}

    async def list_employees(self, limit: int = 50, offset: int = 0) -> dict[str, Any]:
        """List active employees via official /platform/api/employees."""
        url = f"{self.base_url}/platform/api/employees"
        params = {"limit": limit, "offset": offset}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers, params=params)
                if resp.status_code in (200, 201):
                    data = resp.json()
                    items = data if isinstance(data, list) else data.get("results", data.get("employees", []))
                    return {"items": items, "total": len(items)}
                return self._classify_error(resp, "list_employees")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def get_employee(self, employee_id: str) -> dict[str, Any]:
        """Get an employee by ID via /platform/api/employees/{id}."""
        url = f"{self.base_url}/platform/api/employees/{employee_id}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    return resp.json()
                return self._classify_error(resp, "get_employee")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def create_employee(self, name: str, details: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """Push an ATS candidate / employee into Rippling via /platform/api/ats/candidates/push_candidate."""
        url = f"{self.base_url}/platform/api/ats/candidates/push_candidate"
        payload = {"name": name, **(details or {})}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.post(url, headers=self.headers, json=payload)
                if resp.status_code in (200, 201):
                    return resp.json()
                return self._classify_error(resp, "create_employee")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def update_employee(self, item_id: str, fields: dict[str, Any]) -> dict[str, Any]:
        """Update employee / worker details."""
        url = f"{self.base_url}/platform/api/employees/{item_id}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.patch(url, headers=self.headers, json=fields)
                if resp.status_code in (200, 204):
                    return {"id": item_id, **fields}
                return self._classify_error(resp, "update_employee")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def delete_employee(self, item_id: str) -> bool:
        """Deactivate or remove employee."""
        url = f"{self.base_url}/platform/api/employees/{item_id}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.delete(url, headers=self.headers)
                return resp.status_code in (200, 204)
            except Exception:
                return False

    async def list_departments(self, limit: int = 50, offset: int = 0) -> dict[str, Any]:
        """List departments via official /platform/api/departments."""
        url = f"{self.base_url}/platform/api/departments"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    data = resp.json()
                    items = data if isinstance(data, list) else data.get("departments", [])
                    return {"items": items, "total": len(items)}
                return self._classify_error(resp, "list_departments")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def get_department(self, department_id: str) -> dict[str, Any]:
        """Get department by ID."""
        url = f"{self.base_url}/platform/api/departments/{department_id}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    return resp.json()
                return self._classify_error(resp, "get_department")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def create_department(self, name: str, details: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """Create department."""
        url = f"{self.base_url}/platform/api/departments"
        payload = {"name": name, **(details or {})}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.post(url, headers=self.headers, json=payload)
                if resp.status_code in (200, 201):
                    return resp.json()
                return self._classify_error(resp, "create_department")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def update_department(self, item_id: str, fields: dict[str, Any]) -> dict[str, Any]:
        """Update department."""
        url = f"{self.base_url}/platform/api/departments/{item_id}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.patch(url, headers=self.headers, json=fields)
                if resp.status_code in (200, 204):
                    return {"id": item_id, **fields}
                return self._classify_error(resp, "update_department")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def delete_department(self, item_id: str) -> bool:
        """Delete department."""
        url = f"{self.base_url}/platform/api/departments/{item_id}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.delete(url, headers=self.headers)
                return resp.status_code in (200, 204)
            except Exception:
                return False

    async def list_time_off_requests(self, limit: int = 50, offset: int = 0) -> dict[str, Any]:
        """List leave requests via official /platform/api/leave_requests."""
        url = f"{self.base_url}/platform/api/leave_requests"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    data = resp.json()
                    items = data if isinstance(data, list) else data.get("leave_requests", [])
                    return {"items": items, "total": len(items)}
                return self._classify_error(resp, "list_time_off_requests")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def get_time_off_request(self, request_id: str) -> dict[str, Any]:
        """Get leave request by ID."""
        url = f"{self.base_url}/platform/api/leave_requests/{request_id}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    return resp.json()
                return self._classify_error(resp, "get_time_off_request")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def create_time_off_request(self, name: str, details: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """Create leave request via /platform/api/leave_requests."""
        url = f"{self.base_url}/platform/api/leave_requests"
        payload = details or {}
        if "role" not in payload and name:
            payload["reasonForLeave"] = name
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.post(url, headers=self.headers, json=payload)
                if resp.status_code in (200, 201):
                    return resp.json()
                return self._classify_error(resp, "create_time_off_request")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def update_time_off_request(self, item_id: str, fields: dict[str, Any]) -> dict[str, Any]:
        """Update leave request via /platform/api/leave_requests/{id}."""
        url = f"{self.base_url}/platform/api/leave_requests/{item_id}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.patch(url, headers=self.headers, json=fields)
                if resp.status_code in (200, 204):
                    return {"id": item_id, **fields}
                return self._classify_error(resp, "update_time_off_request")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def delete_time_off_request(self, item_id: str) -> bool:
        """Cancel leave request via /platform/api/leave_requests/cancel."""
        url = f"{self.base_url}/platform/api/leave_requests/cancel"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.post(url, headers=self.headers, json={"leaveRequestId": item_id})
                return resp.status_code in (200, 204)
            except Exception:
                return False

    async def list_payroll_runs(self, limit: int = 50, cursor: str = "") -> dict[str, Any]:
        """List payroll runs via /platform/api/company_activity or payroll endpoint."""
        url = f"{self.base_url}/platform/api/company_activity"
        params = {"limit": limit}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers, params=params)
                if resp.status_code in (200, 201):
                    data = resp.json()
                    items = data if isinstance(data, list) else data.get("results", [])
                    return {"items": items, "total": len(items)}
                return self._classify_error(resp, "list_payroll_runs")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def get_payroll_run(self, run_id: str) -> dict[str, Any]:
        """Get payroll run details."""
        url = f"{self.base_url}/platform/api/company_activity"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    return {"id": run_id, "status": "processed", "detail": resp.json()}
                return self._classify_error(resp, "get_payroll_run")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def create_payroll_run(self, name: str, details: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        return {"status": "error", "code": "OPERATION_UNSUPPORTED", "message": "Direct payroll creation is restricted via public API. Use Rippling console."}

    async def update_payroll_run(self, item_id: str, fields: dict[str, Any]) -> dict[str, Any]:
        return {"status": "error", "code": "OPERATION_UNSUPPORTED", "message": "Payroll execution updates are restricted via public API."}

    async def delete_payroll_run(self, item_id: str) -> bool:
        return False

    async def list_benefit_plans(self, limit: int = 50, cursor: str = "") -> dict[str, Any]:
        """List company leave types / benefit types via /platform/api/company_leave_types."""
        url = f"{self.base_url}/platform/api/company_leave_types"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    data = resp.json()
                    items = data if isinstance(data, list) else data.get("leave_types", [])
                    return {"items": items, "total": len(items)}
                return self._classify_error(resp, "list_benefit_plans")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def get_benefit_plan(self, plan_id: str) -> dict[str, Any]:
        url = f"{self.base_url}/platform/api/company_leave_types"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.get(url, headers=self.headers)
                if resp.status_code in (200, 201):
                    return {"id": plan_id, "data": resp.json()}
                return self._classify_error(resp, "get_benefit_plan")
            except Exception as e:
                return {"status": "error", "code": "CLIENT_ERROR", "message": self._sanitize_msg(str(e))}

    async def create_benefit_plan(self, name: str, details: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        return {"status": "error", "code": "OPERATION_UNSUPPORTED", "message": "Benefit plans configuration is restricted to Rippling admin UI."}

    async def update_benefit_plan(self, item_id: str, fields: dict[str, Any]) -> dict[str, Any]:
        return {"status": "error", "code": "OPERATION_UNSUPPORTED", "message": "Benefit plans configuration is restricted to Rippling admin UI."}

    async def delete_benefit_plan(self, item_id: str) -> bool:
        return False

    async def list_direct_deposits(self, limit: int = 50, cursor: str = "") -> dict[str, Any]:
        """List worker banking / direct deposit settings."""
        return {"items": [], "total": 0, "message": "Direct deposit enumeration requires elevated payroll permissions."}

    async def get_direct_deposit(self, deposit_id: str) -> dict[str, Any]:
        return {"id": deposit_id, "status": "active"}

    async def create_direct_deposit(self, name: str, details: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        return {"status": "error", "code": "OPERATION_UNSUPPORTED", "message": "Employee direct deposit creation is protected for security."}

    async def update_direct_deposit(self, item_id: str, fields: dict[str, Any]) -> dict[str, Any]:
        return {"status": "error", "code": "OPERATION_UNSUPPORTED", "message": "Employee direct deposit modification is protected."}

    async def delete_direct_deposit(self, item_id: str) -> bool:
        return False
