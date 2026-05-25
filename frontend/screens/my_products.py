import flet as ft
from api.client import ensure_token
from api.products import get_products, delete_product
from components.nav_bar import farmer_nav_bar
from components.snackbar import show_snack
from components.ui import empty_state, screen_header, loading_row, status_badge
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    CATEGORY_COLORS,
    abs_image_url,
    surface_card,
    primary_btn,
    outline_btn,
    loading_ring,
    page_scaffold,
    ERROR,
    RADIUS_LG,
)

class MyProductsScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)
        self.products = []
        self.loading = loading_ring(True, 32)
        self.product_list = ft.Column(spacing=14)
        self._rebuild()
        import threading
        threading.Thread(target=self._load, daemon=True).start()

    def _get_user_id(self):
        return str(self.user.get("id") or self.user.get("_id") or "")

    def _load(self):
        self.loading.visible = True
        self.page.update()
        try:
            self.products = get_products(farmer_id=self._get_user_id()) or []
            self._rebuild()
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)
        finally:
            self.loading.visible = False
            self.page.update()

    def _rebuild(self):
        if not self.products:
            self.product_list.controls = [empty_state("🌱", "No products yet", "List your harvest to start selling.", "Add Product", lambda e: self.navigate_to("add_product", user=self.user))]
        else:
            self.product_list.controls = [self._card(p) for p in self.products]

    def _card(self, product):
        cat = (product.get("category") or "other").lower()
        img = abs_image_url(product.get("image_url") or "")
        hero = ft.Image(src=img, width=72, height=72, fit=ft.ImageFit.COVER, border_radius=14) if img else ft.Container(width=72, height=72, border_radius=14, bgcolor=SOFT_BG, content=ft.Text("🌾", size=28), alignment=ft.alignment.center)
        return surface_card(
            ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        spacing=14,
                        controls=[
                            hero,
                            ft.Column(
                                expand=True,
                                spacing=4,
                                controls=[
                                    ft.Text(product.get("name", ""), size=17, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                    ft.Text(f"{product.get('location', '')}", size=12, color=TEXT_SECONDARY),
                                    ft.Text(f"₹{float(product.get('price_per_unit') or 0):.2f}/{product.get('unit', '')}", size=14, weight=ft.FontWeight.BOLD, color=PRIMARY),
                                ],
                            ),
                            status_badge(cat),
                        ],
                    ),
                    ft.Text(f"Stock: {product.get('quantity_available', 0)} {product.get('unit', '')}", size=12, color=TEXT_SECONDARY),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.END,
                        spacing=8,
                        controls=[
                            outline_btn("Delete", lambda e, p=product: self._delete(p), height=38, color=ERROR),
                        ],
                    ),
                ],
            ),
            padding=16,
        )

    def _delete(self, product):
        pid = product.get("_id") or product.get("id")
        if not pid:
            return
        try:
            delete_product(pid)
            show_snack(self.page, "Product removed")
            self._load()
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)

    def build(self):
        body = ft.Container(
            padding=20,
            content=ft.Column(
                spacing=14,
                controls=[
                    screen_header("My Products", on_back=lambda e: self.navigate_to("farmer_dashboard", user=self.user), on_refresh=lambda e: self._load()),
                    ft.Row(alignment=ft.MainAxisAlignment.END, controls=[primary_btn("Add New", lambda e: self.navigate_to("add_product", user=self.user), height=42, icon=ft.icons.ADD)]),
                    loading_row(self.loading),
                    ft.Text(f"{len(self.products)} listed", size=13, color=TEXT_SECONDARY),
                    self.product_list,
                ],
            ),
        )
        return page_scaffold(body, farmer_nav_bar(self.page, 1, lambda i: self.navigate_to(["farmer_dashboard", "my_products", "incoming_orders", "profile"][i], user=self.user)))
