import flet as ft
from api.client import ensure_token
from api.products import get_products
from api.orders import get_my_orders
from components.product_card import ProductCard
from components.nav_bar import buyer_nav_bar
from components.snackbar import show_snack
from components.ui import empty_state, screen_header

PRIMARY = "#2D6A4F"
SECONDARY = "#52B788"
ACCENT = "#FFB703"
BG = "#F8F9FA"
TEXT_DARK = "#1B4332"
TEXT_MID = "#4F5D75"

CATEGORIES = [
    ("🥬", "Vegetables", "vegetables"),
    ("🍎", "Fruits", "fruits"),
    ("🌾", "Grains", "grains"),
    ("🥛", "Dairy", "dairy"),
    ("🌶️", "Spices", "spices"),
]


class BuyerDashboardScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)

        self.featured = []
        self.order_count = 0
        self.loading = ft.ProgressRing(visible=True, color=PRIMARY, width=32, height=32)
        self.body = ft.Column(spacing=20, controls=[])
        self._build_body()
        import threading
        threading.Thread(target=self._load_data, daemon=True).start()

    def _load_data(self):
        self.loading.visible = True
        self.page.update()
        try:
            self.featured = (get_products() or [])[:6]
            orders = get_my_orders() or []
            self.order_count = len(orders)
            self._build_body()
        except Exception as ex:
            show_snack(self.page, f"Could not load dashboard: {ex}", success=False)
            self._build_body()
        finally:
            self.loading.visible = False
            self.page.update()

    def _navigate(self, index: int):
        if index == 0:
            self.navigate_to("buyer_dashboard", user=self.user)
        elif index == 1:
            self.navigate_to("buyer_home", user=self.user)
        elif index == 2:
            self.navigate_to("my_orders", user=self.user)
        elif index == 3:
            self.navigate_to("profile", user=self.user)

    def _category_chip(self, emoji: str, label: str, cat: str):
        return ft.Container(
            padding=ft.padding.symmetric(horizontal=16, vertical=10),
            border_radius=20,
            bgcolor="#FFFFFF",
            shadow=ft.BoxShadow(color="#00000012", blur_radius=8, offset=ft.Offset(0, 3)),
            border=ft.border.all(1, "#E8F5E9"),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
                tight=True,
                controls=[
                    ft.Text(emoji, size=22),
                    ft.Text(label, size=11, color=TEXT_DARK, weight=ft.FontWeight.W_500),
                ],
            ),
            on_click=lambda e, c=cat: self.navigate_to("buyer_home", user=self.user),
            ink=True,
        )

    def _stat_card(self, emoji, value, label, bg):
        return ft.Container(
            expand=True,
            height=80,
            border_radius=18,
            bgcolor=bg,
            padding=14,
            content=ft.Column(
                spacing=2,
                tight=True,
                controls=[
                    ft.Text(emoji, size=22),
                    ft.Text(str(value), size=18, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    ft.Text(label, size=11, color="#FFFFFFCC"),
                ],
            ),
        )

    def _build_body(self):
        name = self.user.get("name", "Buyer")
        featured_cards = [
            ProductCard(
                p,
                lambda e, p=p: self.navigate_to(
                    "product_detail",
                    user=self.user,
                    product={**p, "back_route": "buyer_dashboard"},
                ),
            ).build()
            for p in self.featured
        ]

        self.body.controls = [
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        spacing=2,
                        tight=True,
                        controls=[
                            ft.Text(f"Hello, {name} 👋", size=22, weight=ft.FontWeight.BOLD, color=TEXT_DARK),
                            ft.Text("Discover fresh farm produce", size=13, color=TEXT_MID),
                        ],
                    ),
                    ft.Container(
                        width=46,
                        height=46,
                        border_radius=23,
                        bgcolor=SECONDARY,
                        content=ft.Text(
                            name[0].upper() if name else "B",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color="#FFFFFF",
                            text_align=ft.TextAlign.CENTER,
                        ),
                        alignment=ft.alignment.center,
                    ),
                ],
            ),
            ft.Row(
                spacing=12,
                controls=[
                    self._stat_card("🛒", self.order_count, "My Orders", PRIMARY),
                    self._stat_card("🌾", len(self.featured), "Featured", "#40916C"),
                ],
            ),
            ft.Text("Browse by Category", size=16, weight=ft.FontWeight.BOLD, color=TEXT_DARK),
            ft.Row(
                scroll=ft.ScrollMode.AUTO,
                spacing=10,
                controls=[self._category_chip(e, l, c) for e, l, c in CATEGORIES],
            ),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text("Featured Products", size=16, weight=ft.FontWeight.BOLD, color=TEXT_DARK),
                    ft.TextButton(
                        "See all",
                        on_click=lambda e: self.navigate_to("buyer_home", user=self.user),
                        style=ft.ButtonStyle(color=PRIMARY),
                    ),
                ],
            ),
            ft.Column(
                spacing=12,
                controls=featured_cards
                if featured_cards
                else [
                    empty_state(
                        "🛒",
                        "No products yet",
                        "Check back soon for fresh listings.",
                        action_label="Open Marketplace",
                        on_action=lambda e: self.navigate_to("buyer_home", user=self.user),
                    )
                ],
            ),
            ft.Container(height=16),
        ]

    def build(self):
        return ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(
                    expand=True,
                    bgcolor=BG,
                    content=ft.ListView(
                        expand=True,
                        padding=ft.padding.symmetric(horizontal=20, vertical=20),
                        spacing=16,
                        controls=[
                            screen_header(
                                "Home",
                                on_back=lambda e: self.navigate_to("buyer_home", user=self.user),
                                on_refresh=lambda e: self._load_data(),
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.CENTER,
                                controls=[self.loading],
                            ),
                            self.body,
                        ],
                    ),
                ),
                buyer_nav_bar(self.page, 0, self._navigate),
            ],
        )
