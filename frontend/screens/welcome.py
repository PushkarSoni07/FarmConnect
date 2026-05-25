import flet as ft
from theme import (
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    PRIMARY,
    logo_widget,
    feature_card,
    stat_pill,
    white_btn,
    outline_btn,
    gradient_container,
    GRADIENT_HEADER,
    RADIUS_XL,
)


class WelcomeScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to

    def build(self):
        w = min(400, (self.page.window_width or 480) - 48)

        return ft.Container(
            expand=True,
            bgcolor=SOFT_BG,
            content=ft.Stack(
                expand=True,
                controls=[
                    ft.Container(
                        top=-120,
                        right=-80,
                        width=280,
                        height=280,
                        border_radius=140,
                        bgcolor="#BBF7D040",
                    ),
                    ft.Container(
                        bottom=80,
                        left=-60,
                        width=200,
                        height=200,
                        border_radius=100,
                        bgcolor="#86EFAC30",
                    ),
                    ft.ListView(
                        expand=True,
                        padding=ft.padding.symmetric(horizontal=24, vertical=32),
                        spacing=0,
                        controls=[
                            ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=0,
                                controls=[
                                    logo_widget(96),
                                    ft.Container(height=20),
                                    ft.Text(
                                        "FarmConnect",
                                        size=36,
                                        weight=ft.FontWeight.BOLD,
                                        color=TEXT_PRIMARY,
                                    ),
                                    ft.Container(height=8),
                                    ft.Text(
                                        "किसान से सीधा आपके घर तक",
                                        size=16,
                                        color=PRIMARY,
                                        weight=ft.FontWeight.W_600,
                                        text_align=ft.TextAlign.CENTER,
                                    ),
                                    ft.Text(
                                        "Direct farm-to-table marketplace",
                                        size=14,
                                        color=TEXT_SECONDARY,
                                        text_align=ft.TextAlign.CENTER,
                                    ),
                                    ft.Container(height=32),
                                    ft.Row(
                                        alignment=ft.MainAxisAlignment.CENTER,
                                        wrap=True,
                                        spacing=12,
                                        run_spacing=12,
                                        controls=[
                                            feature_card("🚫", "No Middlemen", "Direct trade"),
                                            feature_card("💰", "Fair Prices", "Best value"),
                                            feature_card("🚀", "Fast Delivery", "Fresh & quick"),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Container(height=40),
                            gradient_container(
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_AROUND,
                                    controls=[
                                        stat_pill("1000+", "Farmers"),
                                        ft.Container(width=1, height=40, bgcolor="#FFFFFF40"),
                                        stat_pill("5000+", "Products"),
                                        ft.Container(width=1, height=40, bgcolor="#FFFFFF40"),
                                        stat_pill("10K+", "Orders"),
                                    ],
                                ),
                                colors=GRADIENT_HEADER,
                                radius=RADIUS_XL,
                                padding=24,
                            ),
                            ft.Container(height=32),
                            ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=14,
                                controls=[
                                    white_btn("Login", on_click=lambda e: self.navigate_to("login"), width=w, height=56),
                                    outline_btn(
                                        "Create Account",
                                        on_click=lambda e: self.navigate_to("register"),
                                        width=w,
                                        height=56,
                                        color=PRIMARY,
                                    ),
                                    ft.Text(
                                        "Trusted by farmers & buyers across India",
                                        size=12,
                                        color=TEXT_SECONDARY,
                                        text_align=ft.TextAlign.CENTER,
                                    ),
                                ],
                            ),
                            ft.Container(height=24),
                        ],
                    ),
                ],
            ),
        )
