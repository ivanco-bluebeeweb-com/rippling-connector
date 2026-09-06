"""Panel UI for Rippling Connector following UI_INTERFACE_STANDARD.md and AUTH_AND_CREDENTIALS_STANDARD.md."""
from __future__ import annotations
from imperal_sdk import ui
from app import ext

def _settings_button() -> ui.UINode:
    return ui.Button(
        "App settings",
        variant="secondary",
        size="sm",
        icon="settings",
        on_click=ui.Call("__panel__rippling_settings")
    )

def _help_modal() -> ui.UINode:
    return ui.Modal(
        trigger=ui.Button("How do I connect Rippling?", variant="ghost", size="sm"),
        title="Connecting Rippling",
        children=[
            ui.Text(
                "1. Sign in to your Rippling admin console at app.rippling.com.\n"
                "2. Navigate to Company Settings > Integrations / API Access.\n"
                "3. Generate an API Token or install a custom app to get an OAuth Bearer Token.\n"
                "4. Paste your API token above and click Connect Rippling.",
                variant="body"
            )
        ]
    )

@ext.panel("rippling_sidebar", slot="left")
async def rippling_sidebar(ctx, **kwargs) -> ui.UINode:
    return ui.Stack(
        direction="v",
        gap=3,
        align="stretch",
        children=[
            ui.Text("Rippling", variant="heading"),
            ui.Text("Manage workforce, employees, departments, teams and leave requests via Rippling Platform REST API.", variant="caption"),
            ui.Divider(),
            ui.Form(
                submit_label="Connect Rippling",
                action=ui.Call("connect_rippling"),
                children=[
                    ui.Stack(
                        direction="v",
                        gap=2,
                        align="stretch",
                        children=[
                            ui.Text("Connection Label", variant="label"),
                            ui.Input(param_name="label", placeholder="e.g. Acme Rippling HR"),
                            ui.Text("API Token / OAuth Token", variant="label"),
                            ui.Input(param_name="api_token", placeholder="Paste Rippling Bearer API Token"),
                            ui.Text("API Base URL (optional)", variant="label"),
                            ui.Input(param_name="base_url", placeholder="https://api.rippling.com"),
                        ]
                    )
                ]
            ),
            _help_modal(),
            ui.Spacer(),
            _settings_button(),
        ]
    )
