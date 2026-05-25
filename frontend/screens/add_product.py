import flet as ft
from api.client import ensure_token
from api.products import create_product, upload_image
from components.snackbar import show_snack
from components.ui import screen_header, loading_row
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER,
    surface_card,
    text_field,
    primary_btn,
    outline_btn,
    loading_ring,
    RADIUS_MD,
    RADIUS_LG,
)

UNITS = ["kg", "dozen", "piece", "quintal", "litre"]
CATEGORIES = ["vegetables", "fruits", "grains", "dairy", "spices", "other"]


class AddProductScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)
        self.image_path = None

        self.prod_name = text_field("Product Name", "e.g. Fresh Tomatoes", ft.icons.ECO_OUTLINED)
        self.description = text_field("Description", "Describe your product", ft.icons.DESCRIPTION_OUTLINED)
        self.description.multiline = True
        self.description.max_lines = 3
        self.price = text_field("Price per unit (₹)", "40", ft.icons.CURRENCY_RUPEE_ROUNDED)
        self.quantity = text_field("Quantity", "100", ft.icons.SCALE_OUTLINED)
        self.unit = ft.Dropdown(label="Unit", value="kg", options=[ft.dropdown.Option(u) for u in UNITS], border_radius=RADIUS_MD, focused_border_color=PRIMARY, border_color=BORDER)
        self.category = ft.Dropdown(label="Category", value="vegetables", options=[ft.dropdown.Option(c) for c in CATEGORIES], border_radius=RADIUS_MD, focused_border_color=PRIMARY, border_color=BORDER)
        self.location = text_field("Farm Location", "City/Village", ft.icons.LOCATION_ON_OUTLINED)
        self.state = text_field("State", "Maharashtra", ft.icons.MAP_OUTLINED)
        self.upload_label = ft.Text("Tap to upload product photo", size=13, color=TEXT_SECONDARY)
        self.loading = loading_ring(False, 28)
        self.file_picker = ft.FilePicker(on_result=self._on_file)
        self.page.overlay.append(self.file_picker)
        self.submit_btn = primary_btn("Publish Product", on_click=self._on_submit, height=54)

    def _on_file(self, e: ft.FilePickerResultEvent):
        if e.files:
            self.image_path = e.files[0].path
            self.upload_label.value = f"✓ {e.files[0].name}"
            self.upload_label.color = PRIMARY
            self.page.update()

    def _set_loading(self, v: bool):
        self.loading.visible = v
        self.submit_btn.disabled = v
        self.page.update()

    def _on_submit(self, event):
        name = (self.prod_name.value or "").strip()
        desc = (self.description.value or "").strip()
        price = (self.price.value or "").strip()
        qty = (self.quantity.value or "").strip()
        loc = (self.location.value or "").strip()
        state = (self.state.value or "").strip()
        if not all([name, desc, price, qty, loc, state]):
            show_snack(self.page, "Please fill all required fields.", success=False)
            return
        try:
            float(price)
            float(qty)
        except ValueError:
            show_snack(self.page, "Price and quantity must be numbers.", success=False)
            return
        self._set_loading(True)
        try:
            image_url = upload_image(self.image_path) or "" if self.image_path else ""
            create_product({
                "name": name,
                "description": desc,
                "price_per_unit": float(price),
                "unit": self.unit.value,
                "quantity_available": float(qty),
                "category": self.category.value,
                "location": loc,
                "state": state,
                "image_url": image_url,
            })
            show_snack(self.page, "Product published!")
            self.navigate_to("farmer_dashboard", user=self.user)
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)
        finally:
            self._set_loading(False)

    def build(self):
        form = surface_card(
            ft.Column(
                spacing=16,
                controls=[
                    ft.Text("Product details", size=18, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                    self.prod_name,
                    self.description,
                    ft.Row(spacing=12, controls=[ft.Container(expand=True, content=self.price), ft.Container(expand=True, content=self.quantity)]),
                    ft.Row(spacing=12, controls=[ft.Container(expand=True, content=self.unit), ft.Container(expand=True, content=self.category)]),
                    self.location,
                    self.state,
                    ft.Container(
                        padding=20,
                        border_radius=RADIUS_LG,
                        bgcolor=SOFT_BG,
                        border=ft.border.all(1, BORDER),
                        content=ft.Column(
                            spacing=12,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(ft.icons.ADD_PHOTO_ALTERNATE_OUTLINED, size=40, color=PRIMARY),
                                self.upload_label,
                                outline_btn("Choose Image", lambda e: self.file_picker.pick_files(allow_multiple=False, allowed_extensions=["jpg", "jpeg", "png", "webp"]), height=40),
                            ],
                        ),
                    ),
                    loading_row(self.loading),
                    self.submit_btn,
                ],
            ),
            padding=24,
        )
        return ft.Container(
            expand=True,
            bgcolor=SOFT_BG,
            content=ft.ListView(
                padding=20,
                controls=[
                    screen_header("Add Product", on_back=lambda e: self.navigate_to("farmer_dashboard", user=self.user)),
                    form,
                    ft.Container(height=24),
                ],
            ),
        )
