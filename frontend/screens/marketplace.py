import flet as ft
import requests
from api.client import ensure_token
from components.nav_bar import buyer_nav_bar
from components.snackbar import show_snack
from components.ui import empty_state, loading_row
from components.product_card import marketplace_product_card
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER,
    logo_widget,
    avatar,
    text_field,
    loading_ring,
    page_scaffold,
    gradient_container,
    GRADIENT_HEADER,
    RADIUS_MD,
    RADIUS_LG,
)

API_PRODUCTS = "http://localhost:8000/api/products"


class MarketplaceScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)
        self.selected_category = ""

        self.search_field = text_field(
            hint="Search fresh produce, farmers...",
            prefix_icon=ft.icons.SEARCH_ROUNDED,
            on_change=self._on_search_change,
        )
        self.search_field.border_radius = RADIUS_MD
        self.search_field.bgcolor = "#FFFFFF"
        self.search_field.expand = True

        self.categories_row = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=10)
        self.loading = loading_ring(True, 32)
        self.product_grid = ft.GridView(
            runs_count=2,
            max_extent=200,
            child_aspect_ratio=0.78,
            spacing=14,
            run_spacing=14,
            expand=True,
        )
        self.results_container = ft.Container(expand=True)
        self._build_category_chips()
        self._load()

    def _on_search_change(self, e):
        if hasattr(self, "_search_timer") and self._search_timer:
            self._search_timer.cancel()
        import threading
        self._search_timer = threading.Timer(0.4, self._load)
        self._search_timer.start()

    def _chip(self, label, val):
        sel = self.selected_category == val
        return ft.Container(
            padding=ft.padding.symmetric(horizontal=18, vertical=10),
            border_radius=24,
            gradient=ft.LinearGradient(colors=[PRIMARY, "#15803D"]) if sel else None,
            bgcolor=None if sel else "#FFFFFF",
            border=ft.border.all(1.5, PRIMARY if sel else BORDER),
            on_click=lambda e, v=val: self._on_category(v),
            ink=True,
            content=ft.Text(label, size=13, weight=ft.FontWeight.W_600, color="#FFFFFF" if sel else TEXT_PRIMARY),
        )

    def _build_category_chips(self):
        self.categories_row.controls = [
            self._chip("All", ""),
            self._chip("🥬 Veg", "vegetables"),
            self._chip("🍎 Fruit", "fruits"),
            self._chip("🌾 Grain", "grains"),
            self._chip("🥛 Dairy", "dairy"),
            self._chip("🌶️ Spice", "spices"),
        ]

    def _on_category(self, cat):
        self.selected_category = cat
        self._build_category_chips()
        self._load()

    def _load(self):
        def run():
            self.loading.visible = True
            self.page.update()
            try:
                params = {}
                if self.selected_category:
                    params["category"] = self.selected_category
                search = (self.search_field.value or "").strip()
                if search:
                    params["search"] = search
                response = requests.get(API_PRODUCTS, params=params, timeout=15)
                products = response.json() if response.status_code == 200 else []
                if products:
                    self.product_grid.controls = [
                        marketplace_product_card(p, lambda e, prod=p: self.navigate_to("product_detail", user=self.user, product=prod))
                        for p in products
                    ]
                    self.results_container.content = self.product_grid
                else:
                    self.results_container.content = empty_state("🔍", "No products found", "Try another search or category.")
            except Exception as ex:
                show_snack(self.page, f"Error: {ex}", success=False)
            finally:
                self.loading.visible = False
                self.page.update()

        import threading
        threading.Thread(target=run, daemon=True).start()

    def _navigate(self, index: int):
        routes = ["buyer_dashboard", "marketplace", "my_orders", "profile"]
        self.navigate_to(routes[index], user=self.user)

    def build(self):
        name = self.user.get("name", "Guest")
        top = gradient_container(
            ft.Column(
                spacing=14,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=10,
                                controls=[
                                    logo_widget(40),
                                    ft.Column(
                                        spacing=0,
                                        tight=True,
                                        controls=[
                                            ft.Text("FarmConnect", size=18, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                                            ft.Text("Fresh from farm", size=11, color="#FFFFFFAA"),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Row(
                                spacing=4,
                                controls=[
                                    ft.IconButton(
                                        icon=ft.icons.RECEIPT_LONG_OUTLINED,
                                        icon_color="#FFFFFF",
                                        tooltip="My Orders",
                                        on_click=lambda e: self.navigate_to("my_orders", user=self.user),
                                    ),
                                    ft.IconButton(
                                        icon=ft.icons.PERSON_OUTLINE_ROUNDED,
                                        icon_color="#FFFFFF",
                                        on_click=lambda e: self.navigate_to("profile", user=self.user),
                                    ),
                                ],
                            ),
                        ],
                    ),
                    self.search_field,
                ],
            ),
            colors=GRADIENT_HEADER,
            radius=0,
            padding=ft.padding.only(left=16, right=16, top=14, bottom=18),
        )

        body = ft.Container(
            expand=True,
            bgcolor=SOFT_BG,
            padding=ft.padding.symmetric(horizontal=16, vertical=14),
            content=ft.Column(
                expand=True,
                spacing=14,
                controls=[
                    self.categories_row,
                    loading_row(self.loading),
                    self.results_container,
                ],
            ),
        )

        return page_scaffold(ft.Column(spacing=0, controls=[top, body]), buyer_nav_bar(self.page, 1, self._navigate), scroll=False)
