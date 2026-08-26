"""
Serves the current Horizon Theme Settings as a stylesheet.

Referenced directly as a <link> in hooks.py (both app_include_css and
web_include_css) — the same mechanism already used for the Google Fonts
URL, just pointed at our own endpoint instead of a static file. Because it
always reads the Settings singleton fresh, changing a colour and saving is
visible on the next page load — no bench build, no cache clear.

Loaded AFTER horizon_desk.css in both hooks.py lists, on purpose: this
output only ever contains :root{...} custom-property overrides, so it wins
the cascade purely by coming later — no !important needed, and it can never
touch anything horizon_desk.css didn't already expose as a variable.
"""

import colorsys

import frappe
from werkzeug.wrappers import Response

DOCTYPE = "Horizon Theme Settings"

DEFAULT_PRIMARY = "#1D2D44"

# إزاحات الإضاءة دي مستخرجة من الدرجات المسلَّمة يدويًا في horizon_desk.css
# منسوبةً لإضاءة الأساسي (#1D2D44 ≈ L 0.19) — عشان أي أساسي جديد ياخد
# نفس العائلة التدرجية اللي الملف متصمم عليها
_SHADE_OFFSETS = {
    "950": -0.075,
    "900": -0.033,
    "700": 0.07,
    "500": 0.15,
    "300": 0.38,
}


def _shade(hex_color: str, dl: float) -> str:
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    r2, g2, b2 = colorsys.hls_to_rgb(h, max(0.0, min(1.0, l + dl)), s)
    return "#{:02X}{:02X}{:02X}".format(round(r2 * 255), round(g2 * 255), round(b2 * 255))

FONT_STACKS = {
    "Tajawal": ("'Tajawal','Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif",
                "https://fonts.googleapis.com/css2?family=Tajawal:wght@300;400;500;700;800;900&display=swap"),
    "Cairo": ("'Cairo','Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif",
              "https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;700;800;900&display=swap"),
    "Inter": ("'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif",
              "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800;900&display=swap"),
    "System Default": ("-apple-system,BlinkMacSystemFont,'Segoe UI',Tahoma,sans-serif", None),
}


@frappe.whitelist(allow_guest=True)
def theme_css():
    """Returns text/css. allow_guest=True on purpose: horizon_web.css (the
    login page) needs this too, and none of these values are sensitive —
    it's six hex colours, a font name, and three pixel widths."""
    settings = frappe.get_single(DOCTYPE)

    font_choice = settings.font_family or "Tajawal"
    font_stack, font_url = FONT_STACKS.get(font_choice, FONT_STACKS["Tajawal"])

    collapsed_by_default = "1" if (settings.sidebar_default_state or "").startswith("مقفول") else "0"

    lines = []
    if font_url:
        lines.append(f"@import url('{font_url}');")

    primary = settings.primary_color or DEFAULT_PRIMARY

    lines.append(":root{")
    lines.append(f"  --h-navy: {primary};")
    # الدرجات المشتقة (نافبار 900، حدود 300، ...) لازم تتبع الأساسي الجديد
    # وإلا يظهر لونان في نفس الشاشة (مقيس فعليًا: نافبار كحلي وشيبس نبيتي).
    # بتتولّد بس لما الأساسي يتغيّر — مع الافتراضي بنسيب القيم المضبوطة
    # يدويًا في horizon_desk.css زي ما هي، فيفضل ضمان «التركيب لا يغيّر
    # شيئًا» حرفيًا
    if primary.upper() != DEFAULT_PRIMARY:
        try:
            shades = [(s, _shade(primary, dl)) for s, dl in _SHADE_OFFSETS.items()]
            lines.extend(f"  --h-navy-{s}: {v};" for s, v in shades)
        except (ValueError, IndexError):
            # قيمة مشوّهة عدّت من غير validation (تعديل DB مباشر) — نسيب
            # الدرجات المسلَّمة بدل ما نقع 500 على كل صفحة (نفس فلسفة
            # الـclamp الدفاعي تحت)
            pass
    lines.append(f"  --h-steel: {settings.accent_color or '#8FA8CC'};")
    lines.append(f"  --h-blue: {settings.success_color or '#5083BC'};")
    lines.append(f"  --h-amber: {settings.pending_color or '#B8860B'};")
    lines.append(f"  --h-green: {settings.approved_color or '#4E7A5C'};")
    lines.append(f"  --h-red: {settings.rejected_color or '#B04A3F'};")
    lines.append(f"  --h-font: {font_stack};")
    radius = settings.control_radius if settings.control_radius is not None else 7
    lines.append(f"  --h-r-sm: {radius}px;")
    # clamped again here, not just in the doctype's validate() — this
    # endpoint reads the raw stored value directly, so if that ever runs
    # outside the normal save path (a direct DB edit, a future migration)
    # a corrupt value shouldn't be able to make the sidebar wider collapsed
    # than open, or invisible (0px)
    rail_w = max(48, min(120, settings.rail_collapsed_width or 68))
    rail_open = max(160, min(360, settings.rail_open_width or 232))
    lines.append(f"  --h-rail-w: {rail_w}px;")
    lines.append(f"  --h-rail-w-open: {rail_open}px;")
    lines.append(f"  --h-rail-default-collapsed: {collapsed_by_default};")
    lines.append("}")

    css = "\n".join(lines)

    # A whitelisted method that just `return`s a string gets wrapped in
    # Frappe's JSON envelope — {"message": "..."} — which a <link
    # rel="stylesheet"> can't parse as CSS at all. Returning a raw werkzeug
    # Response bypasses that envelope entirely; this is the documented,
    # community-verified way to do it (not a guess at frappe.response
    # internals, which vary enough between versions that it's worth citing:
    # see the Frappe forum thread "Returning plain text from whitelisted
    # method").
    return Response(css, mimetype="text/css", headers={"Cache-Control": "no-store"})
