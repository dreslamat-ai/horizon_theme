app_name = "horizon_theme"
app_title = "Horizon Theme"
app_publisher = "Horizon Smart Systems"
app_description = (
    "Visual re-skin of Frappe Desk (v16+) in the Horizon identity — colours, "
    "typography, buttons, status indicators, forms, and the login screen — "
    "plus a single Settings page (Horizon Theme Settings) to customise all of "
    "it from Desk, live, without touching CSS. One Single DocType, one small "
    "API endpoint that serves it as a stylesheet; no other business logic."
)
app_email = "support@horizonerp.cloud"
app_license = "MIT"
required_apps = []  # theme-only: installs cleanly alongside any app, including ERPNext/HRMS

# ---------------------------------------------------------------------------
# Desk (the /app workspace).
#
# Load order matters and is deliberate:
#   1. horizon_desk.css defines every --h-* variable with its shipped default
#   2. horizon_dashboard.css adds the "Command Center" dashboard component
#      classes (cc-*) — namespaced, additive, only render where a Workspace
#      HTML Block actually uses them (see that file's own header and
#      dashboard-snippet.html for how)
#   3. the live settings endpoint loads LAST — its response only ever
#      contains :root{...} overrides for variables step 1 already declared,
#      so it wins the cascade purely by coming later. No !important needed.
#
# JetBrains Mono is NOT part of Horizon Theme Settings (only the main UI
# font is user-configurable) — it stays a plain static include.
# ---------------------------------------------------------------------------
app_include_css = [
    "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&display=swap",
    "/assets/horizon_theme/css/horizon_desk.css",
    "/assets/horizon_theme/css/horizon_dashboard.css",
    "/api/method/horizon_theme.api.theme_css",
]
app_include_js = [
    "/assets/horizon_theme/js/horizon_rail.js",
]
# horizon_rail.js is the ONLY static JavaScript in this theme, and it's a
# deliberately different category from what was avoided elsewhere: it never
# reads Frappe-internal data (no workspace list, no boot info, no route
# state) — it only toggles a class on <html>, reads the one CSS custom
# property the settings endpoint above sets for it
# (--h-rail-default-collapsed), and listens for generic click events. See
# the file's own header comment for the full reasoning. (Horizon Theme
# Settings' own form page loads a second, form-scoped script —
# horizon_theme_settings.js — but that one is registered automatically by
# Frappe because it lives next to the doctype, not through this hook.)

# ---------------------------------------------------------------------------
# Website / portal pages (/login, /me, error pages). Desk assets above do NOT
# load here — Frappe serves web pages through a separate bundle — so the
# login screen needs its own small stylesheet, and the SAME live settings
# endpoint (it's allow_guest=True for exactly this reason) so a colour or
# font change is consistent on both sides of login, not just inside Desk.
# ---------------------------------------------------------------------------
web_include_css = [
    "/assets/horizon_theme/css/horizon_web.css",
    "/api/method/horizon_theme.api.theme_css",
]
