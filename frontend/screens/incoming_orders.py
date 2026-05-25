import flet as ft
from api.client import ensure_token
from api.orders import get_my_orders, update_order_status, respond_negotiation
from api.negotiations import get_my_negotiations
from components.nav_bar import farmer_nav_bar
from components.snackbar import show_snack
from components.ui import empty_state, status_badge, screen_header, loading_row, section_title
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    surface_card,
    primary_btn,
    outline_btn,
    loading_ring,
    page_scaffold,
    card_shadow,
    RADIUS_LG,
    ERROR,
)

class IncomingOrdersScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)
        self.orders = []
        self.negotiations = []
        self.loading = loading_ring(True, 32)
        self.action_loading = loading_ring(False, 24)
        self.order_list = ft.Column(spacing=14)
        self.negotiation_list = ft.Column(spacing=14)
        self._rebuild()
        import threading
        threading.Thread(target=self._load, daemon=True).start()

    def _load(self):
        self.loading.visible = True
        self.page.update()
        try:
            self.orders = get_my_orders() or []
            self.negotiations = []
            self._rebuild()
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)
        finally:
            self.loading.visible = False
            self.page.update()

    def _rebuild(self):
        self.order_list.controls = [self._order_card(o) for o in self.orders] if self.orders else [
            empty_state("📭", "No incoming orders", "Orders from buyers appear here.")
        ]
        self.negotiation_list.controls = [self._neg_card(n) for n in self.negotiations] if self.negotiations else [
            empty_state("🤝", "No negotiations", "Price offers from buyers appear here.")
        ]

    def _order_card(self, order):
        status = str(order.get("status", "pending")).lower()
        actions = []
        if status == "pending":
            actions = [
                primary_btn("Confirm", lambda e, o=order: self._upd(o, "confirmed"), height=40),
                outline_btn("Reject", lambda e, o=order: self._upd(o, "rejected"), height=40, color=ERROR),
            ]
        elif status == "confirmed":
            actions = [primary_btn("Mark Shipped", lambda e, o=order: self._upd(o, "shipped"), height=40)]

        return surface_card(
            ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(spacing=4, tight=True, controls=[
                                ft.Text(order.get("product_name", "Product"), size=17, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                ft.Text(f"Buyer: {order.get('buyer_name', '')}", size=13, color=TEXT_SECONDARY),
                            ]),
                            status_badge(status),
                        ],
                    ),
                    ft.Row(controls=[
                        ft.Text(f"Qty: {order.get('quantity', 0)} {order.get('unit', '')}", size=13, color=TEXT_SECONDARY),
                        ft.Text(f"₹{float(order.get('total_price') or 0):.2f}", size=15, weight=ft.FontWeight.BOLD, color=PRIMARY),
                    ]),
                    ft.Row(spacing=8, controls=actions) if actions else ft.Container(),
                ],
            ),
            padding=18,
        )

    def _neg_card(self, neg):
        status = str(neg.get("status", "pending")).lower()
        actions = []
        if status == "pending":
            actions = [
                primary_btn("Accept", lambda e, n=neg: self._neg(n, "accepted"), height=40),
                outline_btn("Reject", lambda e, n=neg: self._neg(n, "rejected"), height=40, color=ERROR),
            ]
        return surface_card(
            ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(spacing=4, tight=True, controls=[
                                ft.Text(neg.get("product_name", ""), size=16, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                ft.Text(neg.get("buyer_name", ""), size=12, color=TEXT_SECONDARY),
                            ]),
                            status_badge(status),
                        ],
                    ),
                    ft.Text(f"Offer: ₹{float(neg.get('offered_price') or 0):.2f}", size=15, weight=ft.FontWeight.W_600, color=PRIMARY),
                    ft.Row(spacing=8, controls=actions) if actions else ft.Container(),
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
            show_snack(self.page, f"Order {status}")
            self._load()
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)
        finally:
            self.action_loading.visible = False
            self.page.update()

    def _neg(self, neg, status):
        nid = neg.get("_id") or neg.get("id")
        if not nid:
            return
        self.action_loading.visible = True
        self.page.update()
        try:
            respond_negotiation(str(nid), status)
            show_snack(self.page, "Offer accepted — order created!" if status == "accepted" else "Offer rejected")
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
                    screen_header("Incoming Orders", on_back=lambda e: self.navigate_to("farmer_dashboard", user=self.user), on_refresh=lambda e: self._load()),
                    loading_row(self.loading, self.action_loading),
                    section_title(f"Orders ({len(self.orders)})"),
                    self.order_list,
                    section_title(f"Negotiations ({len(self.negotiations)})"),
                    self.negotiation_list,
                    ft.Container(height=12),
                ],
            ),
        )
        return page_scaffold(body, farmer_nav_bar(self.page, 2, lambda i: self.navigate_to(["farmer_dashboard", "my_products", "incoming_orders", "profile"][i], user=self.user)))
