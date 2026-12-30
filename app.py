"""Extension declaration, capabilities, health check for Rippling Connector."""
from __future__ import annotations
import json
from imperal_sdk import ChatExtension, Extension

ext = Extension(
    "rippling-connector",
    version="0.1.0",
    display_name="Rippling",
    icon="icon.svg",
    capabilities=["rippling:manage"],
    description="Official Imperal connector for Rippling (C28. Payroll & Benefits Administration). Manage operations securely."
)

chat = ChatExtension(ext)

@ext.health_check
async def health_check(ctx) -> dict:
    raw = await ctx.secrets.get("rippling_connections")
    try:
        count = len(json.loads(raw)) if raw else 0
    except Exception:
        count = 0
    return {
        "healthy": True,
        "detail": f"{count} Rippling connection(s) configured." if count else "Not connected yet."
    }

# Declared secrets (SDK 6.21.0 manifest parity)
ext.secret(
    name='rippling_connections',
    description='Stored encrypted connections and credentials for rippling-connector',
    required=False,
)
