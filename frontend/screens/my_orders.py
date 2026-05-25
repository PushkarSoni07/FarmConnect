import flet as ft
from api.client import ensure_token
from api.orders import get_my_orders, update_order_status
from components.nav_bar import buyer_nav_bar
from components.snackbar import show_snack
from components.ui import empty_state, status_badge, screen_header, loading_row, section_title
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    STATUS_COLORS,
    surface_card,
    primary_btn,
    loading_ring,
    page_scaffold,
)

class MyOrdersScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)
        self.orders = []
        self.loading = loading_ring(True, 32)
        self.action_loading = loading_ring(False, 24)
        self.order_list = ft.Column(spacing=14)
        self._rebuild()
        import threading
        threading.Thread(target=self._load, daemon=True).start()

    def _load(self):
        self.loading.visible = True
        self.page.update()
        try:
            self.orders = get_my_orders() or []
            self._rebuild()
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)
        finally:
            self.loading.visible = False
            self.page.update()

    def _rebuild(self):
        if not self.orders:
            self.order_list.controls = [
                empty_state("🛍️", "No orders yet", "Browse the marketplace to place your first order.", "Shop Now", lambda e: self.navigate_to("buyer_home", user=self.user))
            ]
        else:
            self.order_list.controls = [self._card(o) for o in self.orders]

    def _tracker(self, status):
        steps = ["pending", "confirmed", "shipped", "delivered"]
        idx = steps.index(status) if status in steps else 0
        dots = []
        for i, s in enumerate(steps):
            c = STATUS_COLORS.get(s, "#CBD5E1") if i <= idx else "#E2E8F0"
            dots.append(ft.Container(width=12, height=12, border_radius=6, bgcolor=c, border=ft.border.all(2, "#FFFFFF"), shadow=ft.BoxShadow(color="#00000010", blur_radius=4)))
            if i < len(steps) - 1:
                dots.append(ft.Container(height=3, expand=True, bgcolor=c if i < idx else "#E2E8F0"))
        return ft.Column(spacing=6, controls=[ft.Row(spacing=4, controls=dots), ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text(s.capitalize(), size=9, color=TEXT_SECONDARY) for s in steps])])

    def _card(self, order):
        status = str(order.get("status", "pending")).lower()
        action = primary_btn("Mark Delivered", lambda e, o=order: self._upd(o, "delivered"), height=42) if status == "shipped" else None
        return surface_card(
            ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(spacing=4, tight=True, controls=[
                                ft.Text(order.get("product_name", ""), size=17, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                ft.Text(f"From {order.get('farmer_name', '')}", size=13, color=TEXT_SECONDARY),
                            ]),
                            status_badge(status),
                        ],
                    ),
                    ft.Row(controls=[
                        ft.Text(f"{order.get('quantity', 0)} {order.get('unit', '')}", size=13, color=TEXT_SECONDARY),
                        ft.Text(f"₹{float(order.get('total_price') or 0):.2f}", size=16, weight=ft.FontWeight.BOLD, color=PRIMARY),
                    ]),
                    self._tracker(status),
                    action if action else ft.Container(),
                ],
            ),
            padding=18,
        )

    def _upd(self, order, status):
        oid = order.get("_id") or order.get("id")
        if not oid:
            return
        self.action_loading.visible = True
        self.page.update()
        try:
            update_order_status(str(oid), status)
            show_snack(self.page, "Marked as delivered")
            self._load()
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)
        finally:
            self.action_loading.visible = False
            self.page.update()

    def build(self):
        body = ft.Container(
            padding=20,
            content=ft.Column(
                spacing=16,
                controls=[
                    screen_header("My Orders", on_back=lambda e: self.navigate_to("buyer_home", user=self.user), on_refresh=lambda e: self._load()),
                    loading_row(self.loading, self.action_loading),
                    self.order_list,
                    ft.Container(height=12),
                ],
            ),
        )
        return page_scaffold(body, buyer_nav_bar(self.page, 2, lambda i: self.navigate_to(["buyer_dashboard", "buyer_home", "my_orders", "profile"][i], user=self.user)))
