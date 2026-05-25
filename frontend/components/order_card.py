import flet as ft
from theme import TEXT_PRIMARY, TEXT_SECONDARY, PRIMARY, surface_card, status_badge, primary_btn


class OrderCard:
    def __init__(self, order: dict, action_label: str = None, on_action=None):
        self.order = order
        self.action_label = action_label
        self.on_action = on_action

    def build(self):
        o = self.order
        status = str(o.get("status", "pending")).lower()
        return surface_card(
            ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=4,
                                tight=True,
                                controls=[
                                    ft.Text(o.get("product_name", "Product"), size=16, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY, max_lines=1),
                                    ft.Text(o.get("buyer_name") or o.get("farmer_name") or "", size=12, color=TEXT_SECONDARY),
                                ],
                            ),
                            status_badge(status),
                        ],
                    ),
                    ft.Row(
                        controls=[
                            ft.Text(f"Qty: {o.get('quantity', 0)} {o.get('unit', '')}", size=13, color=TEXT_SECONDARY),
                            ft.Text(f"₹{float(o.get('total_price') or 0):.2f}", size=15, weight=ft.FontWeight.BOLD, color=PRIMARY),
                        ],
                    ),
                    primary_btn(self.action_label, self.on_action, height=40) if self.on_action and self.action_label else ft.Container(),
                ],
            ),
            padding=16,
        )
