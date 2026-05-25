"""FarmConnect premium agritech design system."""
import os
import flet as ft

# ── Colors ──────────────────────────────────────────────────────────
PRIMARY = "#16A34A"
DARK_GREEN = "#14532D"
SOFT_BG = "#ECFDF5"
CARD_BG = "#FFFFFF"
ACCENT_YELLOW = "#FACC15"
TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
BORDER = "#D1FAE5"
ERROR = "#DC2626"
SUCCESS = PRIMARY

GRADIENT_GREEN = [PRIMARY, "#22C55E", DARK_GREEN]
GRADIENT_HEADER = ["#16A34A", "#15803D"]

STATUS_COLORS = {
    "pending": "#F59E0B",
    "confirmed": "#3B82F6",
    "shipped": "#8B5CF6",
    "delivered": "#16A34A",
    "rejected": "#DC2626",
    "accepted": "#16A34A",
}

CATEGORY_COLORS = {
    "vegetables": "#16A34A",
    "fruits": "#EA580C",
    "grains": "#A16207",
    "dairy": "#2563EB",
    "spices": "#DC2626",
    "other": "#64748B",
}

CATEGORY_ICONS = {
    "vegetables": "🥬",
    "fruits": "🍎",
    "grains": "🌾",
    "dairy": "🥛",
    "spices": "🌶️",
    "other": "📦",
}

FONT = "Outfit"
RADIUS_SM = 12
RADIUS_MD = 16
RADIUS_LG = 20
RADIUS_XL = 24
MAX_CONTENT_WIDTH = 520

_LOGO_PATHS = [
    os.path.join(os.path.dirname(__file__), "assets", "logo.png"),
    os.path.join(os.path.dirname(__file__), "assets", "logo.jpg"),
]


def logo_path() -> str:
    for p in _LOGO_PATHS:
        if os.path.isfile(p):
            return p
    return ""


def soft_shadow(opacity=0.08, blur=24, y=8):
    return ft.BoxShadow(
        color=f"#{int(opacity * 255):02x}000000"[-8:] if False else f"#000000{int(opacity * 255):02x}",
        blur_radius=blur,
        offset=ft.Offset(0, y),
    )


def card_shadow():
    return ft.BoxShadow(color="#0F172A14", blur_radius=28, offset=ft.Offset(0, 10))


def status_badge(status: str) -> ft.Container:
    """Styled status chip: pending=orange, confirmed=blue, shipped=purple, delivered=green."""
    s = str(status or "pending").lower()
    color = STATUS_COLORS.get(s, "#64748B")
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=12, vertical=6),
        border_radius=20,
        bgcolor=f"{color}18",
        border=ft.border.all(1, color),
        content=ft.Text(
            s.replace("_", " ").capitalize(),
            size=12,
            color=color,
            weight=ft.FontWeight.W_700,
        ),
    )


def page_bg():
    return SOFT_BG


def gradient_container(content, colors=None, radius=RADIUS_LG, padding=0, expand=False):
    return ft.Container(
        expand=expand,
        padding=padding,
        border_radius=radius,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=colors or GRADIENT_GREEN,
        ),
        content=content,
    )


def logo_widget(size: int = 80, show_name: bool = False):
    path = logo_path()
    if path:
        img = ft.Image(src=path, width=size, height=size, fit=ft.ImageFit.CONTAIN, border_radius=size // 4)
        body = img
    else:
        body = ft.Container(
            width=size,
            height=size,
            border_radius=size // 2,
            gradient=ft.LinearGradient(
                begin=ft.alignment.top_left,
                end=ft.alignment.bottom_right,
                colors=GRADIENT_GREEN,
            ),
            shadow=card_shadow(),
            content=ft.Icon(ft.icons.AGRICULTURE_ROUNDED, color="#FFFFFF", size=int(size * 0.45)),
            alignment=ft.alignment.center,
        )
    if not show_name:
        return body
    return ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=10,
        controls=[
            body,
            ft.Text("FarmConnect", size=28, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
        ],
    )


def avatar(name: str, size: int = 48, on_tap=None):
    letter = (name or "U")[0].upper()
    return ft.Container(
        width=size,
        height=size,
        border_radius=size // 2,
        gradient=ft.LinearGradient(colors=["#22C55E", PRIMARY]),
        content=ft.Text(letter, size=size // 2.2, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
        alignment=ft.alignment.center,
        on_click=on_tap,
    )


def surface_card(content, padding=20, radius=RADIUS_LG, on_click=None, border=True):
    return ft.Container(
        padding=padding,
        border_radius=radius,
        bgcolor=CARD_BG,
        border=ft.border.all(1, BORDER) if border else None,
        shadow=card_shadow(),
        on_click=on_click,
        ink=bool(on_click),
        content=content,
    )


def glass_card(content, width=None, padding=28):
    return ft.Container(
        width=width,
        padding=padding,
        border_radius=RADIUS_XL,
        bgcolor="#FFFFFFE6",
        border=ft.border.all(1, "#FFFFFF80"),
        shadow=card_shadow(),
        content=content,
    )


def text_field(label="", hint="", prefix_icon=None, password=False, **kwargs):
    base = dict(
        label=label,
        hint_text=hint,
        border_radius=RADIUS_MD,
        focused_border_color=PRIMARY,
        border_color=BORDER,
        bgcolor="#FFFFFF",
        label_style=ft.TextStyle(color=TEXT_SECONDARY, size=13),
        text_style=ft.TextStyle(color=TEXT_PRIMARY, size=15),
    )
    if prefix_icon:
        base["prefix_icon"] = prefix_icon
    if password:
        base["password"] = True
        base["can_reveal_password"] = True
    base.update(kwargs)
    return ft.TextField(**base)


def primary_btn(text, on_click=None, width=None, height=52, icon=None):
    content = ft.Row(
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=8,
        controls=([ft.Icon(icon, color="#FFFFFF", size=20)] if icon else [])
        + [ft.Text(text, size=16, weight=ft.FontWeight.BOLD, color="#FFFFFF")],
    )
    return ft.ElevatedButton(
        content=content,
        on_click=on_click,
        width=width,
        height=height,
        style=ft.ButtonStyle(
            bgcolor={"": PRIMARY, "hovered": "#15803D"},
            color="#FFFFFF",
            shape=ft.RoundedRectangleBorder(radius=RADIUS_MD),
            elevation={"": 0, "hovered": 4},
        ),
    )


def outline_btn(text, on_click=None, width=None, height=52, color=PRIMARY):
    return ft.OutlinedButton(
        content=ft.Text(text, size=16, weight=ft.FontWeight.W_600, color=color),
        on_click=on_click,
        width=width,
        height=height,
        style=ft.ButtonStyle(
            color=color,
            side=ft.BorderSide(2, color),
            shape=ft.RoundedRectangleBorder(radius=RADIUS_MD),
        ),
    )


def white_btn(text, on_click=None, width=None, height=56):
    return ft.ElevatedButton(
        content=ft.Text(text, size=17, weight=ft.FontWeight.BOLD, color=PRIMARY),
        on_click=on_click,
        width=width,
        height=height,
        style=ft.ButtonStyle(
            bgcolor={"": "#FFFFFF", "hovered": SOFT_BG},
            shape=ft.RoundedRectangleBorder(radius=28),
            elevation={"": 2, "hovered": 8},
        ),
    )


def stat_card(icon: str, title: str, value, bg_colors=None):
    return ft.Container(
        expand=True,
        height=118,
        padding=18,
        border_radius=RADIUS_LG,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=bg_colors or ["#22C55E", PRIMARY],
        ),
        shadow=card_shadow(),
        content=ft.Column(
            spacing=6,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(icon, size=24),
                ft.Text(str(value), size=26, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                ft.Text(title, size=12, color="#FFFFFFCC"),
            ],
        ),
    )


def action_tile(icon, label, on_click, icon_color=PRIMARY):
    return ft.Container(
        expand=True,
        height=96,
        border_radius=RADIUS_LG,
        bgcolor=CARD_BG,
        border=ft.border.all(1, BORDER),
        shadow=ft.BoxShadow(color="#0F172A0A", blur_radius=16, offset=ft.Offset(0, 6)),
        padding=12,
        on_click=on_click,
        ink=True,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
            controls=[
                ft.Container(
                    width=44,
                    height=44,
                    border_radius=14,
                    bgcolor=SOFT_BG,
                    content=ft.Icon(icon, color=icon_color, size=24),
                    alignment=ft.alignment.center,
                ),
                ft.Text(label, size=12, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY, text_align=ft.TextAlign.CENTER),
            ],
        ),
    )


def feature_card(emoji: str, title: str, subtitle: str = ""):
    return ft.Container(
        width=110,
        padding=16,
        border_radius=RADIUS_LG,
        bgcolor=CARD_BG,
        border=ft.border.all(1, BORDER),
        shadow=ft.BoxShadow(color="#0F172A0C", blur_radius=20, offset=ft.Offset(0, 8)),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
            controls=[
                ft.Text(emoji, size=28),
                ft.Text(title, size=13, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY, text_align=ft.TextAlign.CENTER),
                ft.Text(subtitle, size=11, color=TEXT_SECONDARY, text_align=ft.TextAlign.CENTER) if subtitle else ft.Container(),
            ],
        ),
    )


def stat_pill(value: str, label: str):
    return ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=4,
        controls=[
            ft.Text(value, size=22, weight=ft.FontWeight.BOLD, color=PRIMARY),
            ft.Text(label, size=12, color=TEXT_SECONDARY),
        ],
    )


def section_title(text: str, action=None):
    row_controls = [ft.Text(text, size=18, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY)]
    if action:
        row_controls.append(action)
    return ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=row_controls)


def loading_ring(visible=True, size=32):
    return ft.ProgressRing(visible=visible, color=PRIMARY, width=size, height=size, stroke_width=3)


def page_scaffold(content, nav_bar=None, scroll=True):
    body = ft.Container(
        expand=True,
        bgcolor=page_bg(),
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(
                    expand=True,
                    content=ft.ListView(expand=True, spacing=0, padding=0, controls=[content])
                    if scroll
                    else content,
                ),
                nav_bar if nav_bar else ft.Container(),
            ],
        ),
    )
    return body


def centered_page(child, max_width=MAX_CONTENT_WIDTH):
    return ft.Container(
        expand=True,
        bgcolor=page_bg(),
        alignment=ft.alignment.top_center,
        content=ft.Container(width=max_width, expand=True, content=child),
    )


def abs_image_url(path: str) -> str:
    if not path:
        return ""
    return path if path.startswith("http") else f"http://localhost:8000{path}"
