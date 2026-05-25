import flet as ft
from theme import (
    PRIMARY,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    SOFT_BG,
    BORDER,
    CATEGORY_COLORS,
    CATEGORY_ICONS,
    card_shadow,
    abs_image_url,
    RADIUS_LG,
)


class ProductCard:
    def __init__(self, product: dict, on_tap, horizontal: bool = True):
        self.product = product
        self.on_tap = on_tap
        self.horizontal = horizontal

    def build(self):
        p = self.product
        category = (p.get("category") or "other").lower()
        color = CATEGORY_COLORS.get(category, "#64748B")
        emoji = CATEGORY_ICONS.get(category, "📦")
        img_src = abs_image_url(p.get("image_url") or "")
        name = p.get("name", "Product")
        farmer = p.get("farmer_name", "Farmer")
        location = p.get("location", "")
        price = float(p.get("price_per_unit") or 0)
        unit = p.get("unit", "kg")
        qty = p.get("quantity_available", 0)

        image_widget = (
            ft.Image(src=img_src, width=88, height=88, fit=ft.ImageFit.COVER, border_radius=16)
            if img_src
            else ft.Container(
                width=88,
                height=88,
                border_radius=16,
                bgcolor=SOFT_BG,
                content=ft.Text(emoji, size=36),
                alignment=ft.alignment.center,
            )
        )

        if not self.horizontal:
            return self._grid_card(name, farmer, location, price, unit, qty, category, color, image_widget)

        return ft.Container(
            border_radius=RADIUS_LG,
            bgcolor="#FFFFFF",
            padding=16,
            shadow=card_shadow(),
            border=ft.border.all(1, BORDER),
            on_click=self.on_tap,
            ink=True,
            content=ft.Row(
                spacing=14,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(width=4, height=88, bgcolor=color, border_radius=4),
                    image_widget,
                    ft.Column(
                        expand=True,
                        spacing=6,
                        controls=[
                            ft.Text(name, size=16, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                            ft.Text(f"🚜 {farmer}", size=12, color=TEXT_SECONDARY),
                            ft.Text(f"📍 {location}", size=11, color="#94A3B8") if location else ft.Container(),
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Container(
                                        padding=ft.padding.symmetric(horizontal=10, vertical=5),
                                        border_radius=10,
                                        bgcolor=SOFT_BG,
                                        content=ft.Text(f"₹{price:.2f}/{unit}", size=13, color=PRIMARY, weight=ft.FontWeight.BOLD),
                                    ),
                                    ft.Text(f"{qty} {unit}", size=12, color=TEXT_SECONDARY),
                                ],
                            ),
                        ],
                    ),
                    ft.Icon(ft.icons.ARROW_FORWARD_IOS_ROUNDED, color="#CBD5E1", size=16),
                ],
            ),
        )

    def _grid_card(self, name, farmer, location, price, unit, qty, category, color, image_widget):
        img_src = abs_image_url(self.product.get("image_url") or "")
        if img_src:
            hero = ft.Image(
                src=img_src,
                width=float("inf"),
                height=120,
                fit=ft.ImageFit.COVER,
                border_radius=ft.border_radius.only(top_left=RADIUS_LG, top_right=RADIUS_LG),
            )
        else:
            hero = ft.Container(
                height=120,
                bgcolor=SOFT_BG,
                content=ft.Text(CATEGORY_ICONS.get(category, "📦"), size=40),
                alignment=ft.alignment.center,
                border_radius=ft.border_radius.only(top_left=RADIUS_LG, top_right=RADIUS_LG),
            )
        return ft.Container(
            border_radius=RADIUS_LG,
            bgcolor="#FFFFFF",
            border=ft.border.all(1, BORDER),
            shadow=card_shadow(),
            on_click=self.on_tap,
            ink=True,
            content=ft.Column(
                spacing=0,
                controls=[
                    ft.Stack(
                        controls=[
                            ft.Container(
                                height=120,
                                border_radius=ft.border_radius.only(top_left=RADIUS_LG, top_right=RADIUS_LG),
                                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                                content=hero,
                            ),
                            ft.Container(
                                top=10,
                                left=10,
                                content=ft.Container(
                                    padding=ft.padding.symmetric(horizontal=8, vertical=4),
                                    border_radius=8,
                                    bgcolor=color,
                                    content=ft.Text(category.capitalize(), size=10, color="#FFFFFF", weight=ft.FontWeight.W_600),
                                ),
                            ),
                        ],
                    ),
                    ft.Container(
                        padding=12,
                        content=ft.Column(
                            spacing=4,
                            tight=True,
                            controls=[
                                ft.Text(name, size=14, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(farmer, size=11, color=TEXT_SECONDARY, max_lines=1),
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Text(f"₹{price:.1f}/{unit}", size=13, weight=ft.FontWeight.BOLD, color=PRIMARY),
                                        ft.Text(f"{qty} left", size=10, color=TEXT_SECONDARY),
                                    ],
                                ),
                            ],
                        ),
                    ),
                ],
            ),
        )


def marketplace_product_card(product: dict, on_tap):
    return ProductCard(product, on_tap, horizontal=False).build()
