import flet as ft
import requests
from api.client import ensure_token
from components.snackbar import show_snack
from components.ui import screen_header, status_badge
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER,
    CARD_BG,
    CATEGORY_COLORS,
    CATEGORY_ICONS,
    abs_image_url,
    surface_card,
    text_field,
    primary_btn,
    outline_btn,
    avatar,
    card_shadow,
    RADIUS_LG,
    RADIUS_XL,
)

API_ORDERS = "http://localhost:8000/api/orders"
API_NEGOTIATE = "http://localhost:8000/api/negotiate"


class ProductDetailScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None, product=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)
        self.product = product or {}
        self.quantity = 1
        self._max_qty = max(1, int(float(self.product.get("quantity_available") or 1)))

        self.qty_display = ft.Text(str(self.quantity), size=22, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY, text_align=ft.TextAlign.CENTER)
        self.total_display = ft.Text(self._total_label(), size=18, weight=ft.FontWeight.BOLD, color=PRIMARY, text_align=ft.TextAlign.CENTER)
        self.negotiate_price_field = text_field("Your offer (₹)", "e.g. 35", ft.icons.CURRENCY_RUPEE_ROUNDED)
        self.negotiate_dialog = None

    def _unit_price(self) -> float:
        return float(self.product.get("price_per_unit") or 0)

    def _total_label(self) -> str:
        return f"Total: ₹{self._unit_price() * self.quantity:.2f}"

    def _update_qty_ui(self):
        self.qty_display.value = str(self.quantity)
        self.total_display.value = self._total_label()
        self.page.update()

    def _inc_qty(self, e):
        if self.quantity < self._max_qty:
            self.quantity += 1
            self._update_qty_ui()

    def _dec_qty(self, e):
        if self.quantity > 1:
            self.quantity -= 1
            self._update_qty_ui()

    def _buy_now(self, e):
        product_id = self.product.get("_id") or self.product.get("id")
        if not product_id:
            show_snack(self.page, "Invalid product.", success=False)
            return
        token = self.user.get("token", "")
        if not token:
            show_snack(self.page, "Please log in first.", success=False)
            return
        try:
            resp = requests.post(
                API_ORDERS,
                json={"product_id": str(product_id), "quantity": self.quantity},
                headers={"Authorization": f"Bearer {token}"},
                timeout=15,
            )
            if resp.status_code in (200, 201):
                show_snack(self.page, "Order placed!")
                self.navigate_to("my_orders", user=self.user)
            else:
                try:
                    err = resp.json().get("detail", resp.text)
                except Exception:
                    err = resp.text or "Order failed"
                show_snack(self.page, str(err), success=False)
        except Exception as ex:
            show_snack(self.page, f"Connection error: {ex}", success=False)

    def _open_negotiate_dialog(self, e):
        self.negotiate_price_field.value = ""

        def close_dialog(_e=None):
            if self.negotiate_dialog:
                self.negotiate_dialog.open = False
                self.page.update()

        def submit_offer(_e):
            product_id = self.product.get("_id") or self.product.get("id")
            price_str = (self.negotiate_price_field.value or "").strip()
            if not price_str:
                show_snack(self.page, "Enter your offer price.", success=False)
                return
            try:
                offered = float(price_str)
                if offered <= 0:
                    raise ValueError
            except ValueError:
                show_snack(self.page, "Enter a valid price.", success=False)
                return
            token = self.user.get("token", "")
            try:
                resp = requests.post(
                    API_NEGOTIATE,
                    json={"product_id": str(product_id), "offered_price": offered, "message": ""},
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=15,
                )
                if resp.status_code in (200, 201):
                    show_snack(self.page, "Offer sent!")
                    close_dialog()
                else:
                    try:
                        err = resp.json().get("detail", resp.text)
                    except Exception:
                        err = resp.text
                    show_snack(self.page, str(err), success=False)
            except Exception as ex:
                show_snack(self.page, str(ex), success=False)

        self.negotiate_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Negotiate Price", weight=ft.FontWeight.BOLD),
            content=ft.Column(
                tight=True,
                spacing=12,
                controls=[
                    ft.Text(f"Listed: ₹{self._unit_price():.2f}/{self.product.get('unit') or 'unit'}", color=TEXT_SECONDARY),
                    self.negotiate_price_field,
                ],
            ),
            actions=[
                ft.TextButton("Cancel", on_click=close_dialog),
                ft.ElevatedButton("Submit Offer", on_click=submit_offer, style=ft.ButtonStyle(bgcolor=PRIMARY, color="#FFFFFF")),
            ],
        )
        self.page.dialog = self.negotiate_dialog
        self.negotiate_dialog.open = True
        self.page.update()

    def build(self):
        p = self.product
        name = p.get("name") or "Product"
        desc = p.get("description") or "Fresh produce from local farms."
        price = self._unit_price()
        unit = p.get("unit") or "kg"
        qty_avail = p.get("quantity_available") or 0
        category = (p.get("category") or "other").lower()
        farmer = p.get("farmer_name") or "Farmer"
        location = p.get("location") or ""
        state = p.get("state") or ""
        img_url = abs_image_url(p.get("image_url") or "")
        back_route = p.get("back_route", "farmer_dashboard" if self.user.get("role") == "farmer" else "buyer_home")
        cat_color = CATEGORY_COLORS.get(category, PRIMARY)

        hero = (
            ft.Image(src=img_url, expand=True, fit=ft.ImageFit.COVER)
            if img_url
            else ft.Container(
                expand=True,
                bgcolor=SOFT_BG,
                content=ft.Text(CATEGORY_ICONS.get(category, "🌾"), size=72),
                alignment=ft.alignment.center,
            )
        )

        purchase = surface_card(
            ft.Column(
                spacing=16,
                controls=[
                    ft.Text("Order", size=18, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=20,
                        controls=[
                            ft.IconButton(ft.icons.REMOVE_CIRCLE_OUTLINE, icon_color=PRIMARY, icon_size=30, on_click=self._dec_qty),
                            ft.Container(width=72, height=48, border_radius=14, bgcolor=SOFT_BG, border=ft.border.all(1, BORDER), content=self.qty_display, alignment=ft.alignment.center),
                            ft.IconButton(ft.icons.ADD_CIRCLE_OUTLINE, icon_color=PRIMARY, icon_size=30, on_click=self._inc_qty),
                        ],
                    ),
                    self.total_display,
                    primary_btn("Buy Now", on_click=self._buy_now, width=float("inf"), height=54, icon=ft.icons.SHOPPING_BAG_OUTLINED),
                    outline_btn("Negotiate Price", on_click=self._open_negotiate_dialog, width=float("inf"), height=52),
                ],
            ),
        )

        controls = [
            screen_header("Product", on_back=lambda e: self.navigate_to(back_route, user=self.user)),
            ft.Container(
                height=220,
                border_radius=RADIUS_XL,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                shadow=card_shadow(),
                content=hero,
            ),
            ft.Row(
                controls=[
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=12, vertical=6),
                        border_radius=20,
                        bgcolor=cat_color,
                        content=ft.Text(category.capitalize(), size=12, color="#FFFFFF", weight=ft.FontWeight.W_600),
                    ),
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=12, vertical=6),
                        border_radius=20,
                        bgcolor=SOFT_BG,
                        border=ft.border.all(1, BORDER),
                        content=ft.Text(f"✓ {qty_avail} {unit} in stock", size=12, color=PRIMARY, weight=ft.FontWeight.W_600),
                    ),
                ],
            ),
            ft.Text(name, size=28, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
            ft.Text(desc, size=15, color=TEXT_SECONDARY),
            ft.Row(
                spacing=12,
                controls=[
                    ft.Text(f"₹{price:.2f}", size=32, weight=ft.FontWeight.BOLD, color=PRIMARY),
                    ft.Text(f"/ {unit}", size=16, color=TEXT_SECONDARY),
                ],
            ),
            ft.Container(
                padding=14,
                border_radius=RADIUS_LG,
                bgcolor=SOFT_BG,
                border=ft.border.all(1, BORDER),
                content=ft.Row(
                    spacing=10,
                    controls=[
                        ft.Icon(ft.icons.LOCAL_SHIPPING_OUTLINED, color=PRIMARY, size=20),
                        ft.Text(f"🚚 Direct delivery · {qty_avail} {unit} available", size=13, color=TEXT_SECONDARY, expand=True),
                    ],
                ),
            ),
            surface_card(
                ft.Row(
                    spacing=14,
                    controls=[
                        avatar(farmer, 48),
                        ft.Column(
                            spacing=4,
                            expand=True,
                            controls=[
                                ft.Text(farmer, size=16, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                ft.Text(f"📍 {location}, {state}".strip(", "), size=13, color=TEXT_SECONDARY),
                            ],
                        ),
                    ],
                ),
                padding=18,
            ),
        ]

        if self.user.get("role") != "farmer":
            controls.append(purchase)
        else:
            controls.append(
                ft.Container(
                    padding=18,
                    border_radius=RADIUS_LG,
                    bgcolor=SOFT_BG,
                    border=ft.border.all(1, BORDER),
                    content=ft.Text("This is your listing.", color=PRIMARY, weight=ft.FontWeight.W_600),
                )
            )

        return ft.Container(expand=True, bgcolor=SOFT_BG, content=ft.ListView(expand=True, padding=20, spacing=16, controls=controls))
