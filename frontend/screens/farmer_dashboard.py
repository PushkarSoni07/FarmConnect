import flet as ft
from api.client import ensure_token
from api.products import get_products
from api.orders import get_my_orders
from api.negotiations import get_my_negotiations
from components.product_card import ProductCard
from components.nav_bar import farmer_nav_bar
from components.snackbar import show_snack
from components.ui import empty_state, loading_row, section_title
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    avatar,
    stat_card,
    action_tile,
    loading_ring,
    primary_btn,
    page_scaffold,
    gradient_container,
    GRADIENT_HEADER,
    RADIUS_LG,
)


class FarmerDashboardScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)
        self.products = []
        self.orders = []
        self.negotiations = []
        self.stats = {"total_products": 0, "pending_orders": 0, "total_earnings": 0.0, "pending_negotiations": 0}
        self.loading = loading_ring(True, 36)
        self.body = ft.Column(spacing=20, controls=[])
        self._build_body()
        import threading
        threading.Thread(target=self._load_data, daemon=True).start()

    def _get_user_id(self):
        return str(self.user.get("id") or self.user.get("_id") or self.user.get("user_id") or "")

    def _load_data(self):
        self.loading.visible = True
        self.page.update()
        try:
            uid = self._get_user_id()
            self.products = get_products(farmer_id=uid) if uid else []
            self.orders = get_my_orders() or []
            self.negotiations = []
            self.stats["total_products"] = len(self.products)
            self.stats["pending_orders"] = sum(1 for o in self.orders if str(o.get("status", "")).lower() == "pending")
            self.stats["total_earnings"] = sum(float(o.get("total_price") or 0) for o in self.orders if str(o.get("status", "")).lower() == "delivered")
            self.stats["pending_negotiations"] = sum(1 for n in self.negotiations if str(n.get("status", "")).lower() == "pending")
            self._build_body()
        except Exception as ex:
            show_snack(self.page, f"Could not load dashboard: {ex}", success=False)
            self._build_body()
        finally:
            self.loading.visible = False
            self.page.update()

    def _build_body(self):
        name = self.user.get("name", "Farmer")
        recent = [
            ProductCard(p, lambda e, p=p: self.navigate_to("product_detail", user=self.user, product={**p, "back_route": "farmer_dashboard"})).build()
            for p in self.products[:4]
        ]

        self.body.controls = [
            gradient_container(
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column(
                            spacing=4,
                            tight=True,
                            expand=True,
                            controls=[
                                ft.Text(f"Hello, {name} 👋", size=24, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                                ft.Text("Your farm at a glance", size=14, color="#FFFFFFCC"),
                            ],
                        ),
                        avatar(name, 52),
                    ],
                ),
                colors=GRADIENT_HEADER,
                radius=RADIUS_LG,
                padding=22,
            ),
            ft.Row(
                spacing=12,
                controls=[
                    stat_card("📦", "Products", self.stats["total_products"], ["#22C55E", PRIMARY]),
                    stat_card("🧾", "Pending", self.stats["pending_orders"], ["#3B82F6", "#2563EB"]),
                ],
            ),
            ft.Row(
                spacing=12,
                controls=[
                    stat_card("💰", "Earnings", f"₹{self.stats['total_earnings']:.0f}", ["#15803D", "#14532D"]),
                    stat_card("🤝", "Negotiations", self.stats["pending_negotiations"], ["#F59E0B", "#D97706"]),
                ],
            ),
            section_title("Quick Actions"),
            ft.Row(
                spacing=10,
                controls=[
                    action_tile(ft.icons.ADD_CIRCLE_OUTLINE_ROUNDED, "Add Product", lambda e: self.navigate_to("add_product", user=self.user)),
                    action_tile(ft.icons.INVENTORY_2_OUTLINED, "My Products", lambda e: self.navigate_to("my_products", user=self.user), "#15803D"),
                    action_tile(ft.icons.INBOX_OUTLINED, "Orders", lambda e: self.navigate_to("incoming_orders", user=self.user), "#D97706"),
                    action_tile(ft.icons.PERSON_OUTLINE_ROUNDED, "Profile", lambda e: self.navigate_to("profile", user=self.user), "#2563EB"),
                ],
            ),
            section_title("Recent Products", ft.IconButton(icon=ft.icons.REFRESH_ROUNDED, icon_color=PRIMARY, on_click=lambda e: self._load_data())),
            ft.Column(
                spacing=12,
                controls=recent
                if recent
                else [
                    empty_state("🌱", "No products yet", "List your first harvest and start selling.", "Add Product", lambda e: self.navigate_to("add_product", user=self.user))
                ],
            ),
            ft.Container(height=12),
        ]

    def _navigate(self, index: int):
        routes = ["farmer_dashboard", "my_products", "incoming_orders", "profile"]
        self.navigate_to(routes[index], user=self.user)

    def build(self):
        content = ft.Container(
            padding=ft.padding.symmetric(horizontal=20, vertical=16),
            content=ft.Column(spacing=16, controls=[loading_row(self.loading), self.body]),
        )
        return page_scaffold(content, farmer_nav_bar(self.page, 0, self._navigate))
