import flet as ft
from api.client import ensure_token
from api.auth import get_me, update_me, logout, normalize_user
from components.snackbar import show_snack
from components.ui import screen_header, loading_row
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER,
    ERROR,
    gradient_container,
    GRADIENT_HEADER,
    avatar,
    text_field,
    primary_btn,
    outline_btn,
    surface_card,
    loading_ring,
    page_scaffold,
    RADIUS_XL,
)

class ProfileScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.user = user or {}
        ensure_token(self.user)
        self.name_field = text_field("Full Name", "", ft.icons.PERSON_OUTLINE_ROUNDED)
        self.location_field = text_field("Location", "", ft.icons.LOCATION_ON_OUTLINED)
        self.state_field = text_field("State", "", ft.icons.MAP_OUTLINED)
        self.name_field.value = self.user.get("name", "")
        self.location_field.value = self.user.get("location", "")
        self.state_field.value = self.user.get("state", "")
        self.info_col = ft.Column(spacing=6)
        self.loading = loading_ring(True, 28)
        self._info()
        import threading
        threading.Thread(target=self._load_profile, daemon=True).start()

    def _load_profile(self):
        self.loading.visible = True
        self.page.update()
        token = self.user.get("token")
        try:
            me = get_me()
            if me:
                self.user = normalize_user(me, token=token)
                self.name_field.value = self.user.get("name", "")
                self.location_field.value = self.user.get("location", "")
                self.state_field.value = self.user.get("state", "")
            self._info()
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)
            self._info()
        finally:
            self.loading.visible = False
            self.page.update()

    def _info(self):
        role = str(self.user.get("role", "user")).capitalize()
        self.info_col.controls = [
            ft.Text(self.user.get("name", "User"), size=22, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
            ft.Container(
                padding=ft.padding.symmetric(horizontal=12, vertical=4),
                border_radius=12,
                bgcolor="#FFFFFF25",
                content=ft.Text(role, size=12, color="#FFFFFF", weight=ft.FontWeight.W_600),
            ),
            ft.Text(f"📞 {self.user.get('phone', '—')}", size=14, color="#FFFFFFCC"),
            ft.Text(f"📍 {self.user.get('location', '')}, {self.user.get('state', '')}".strip(", "), size=13, color="#FFFFFFCC"),
        ]

    def _save(self, e):
        name = (self.name_field.value or "").strip()
        if not name:
            show_snack(self.page, "Name required", success=False)
            return
        self.loading.visible = True
        self.page.update()
        try:
            updated = update_me(name=name, location=(self.location_field.value or "").strip(), state=(self.state_field.value or "").strip())
            if updated:
                self.user = normalize_user(updated, token=self.user.get("token"))
                self._info()
            show_snack(self.page, "Profile saved")
            self.page.update()
        except Exception as ex:
            show_snack(self.page, str(ex), success=False)
        finally:
            self.loading.visible = False
            self.page.update()

    def _logout(self, e):
        logout()
        self.user = {}
        self.navigate_to("welcome")

    def _back(self, e):
        r = "farmer_dashboard" if self.user.get("role") == "farmer" else "buyer_home"
        self.navigate_to(r, user=self.user)

    def build(self):
        role = self.user.get("role", "buyer")
        from components.nav_bar import farmer_nav_bar, buyer_nav_bar
        nav = farmer_nav_bar(self.page, 3, lambda i: self.navigate_to(["farmer_dashboard", "my_products", "incoming_orders", "profile"][i], user=self.user)) if role == "farmer" else buyer_nav_bar(self.page, 3, lambda i: self.navigate_to(["buyer_dashboard", "buyer_home", "my_orders", "profile"][i], user=self.user))

        body = ft.Container(
            padding=20,
            content=ft.Column(
                spacing=16,
                controls=[
                    screen_header("Profile", on_back=self._back, on_refresh=lambda e: self._load_profile()),
                    loading_row(self.loading),
                    gradient_container(
                        ft.Row(
                            spacing=18,
                            controls=[
                                avatar(self.user.get("name", "U"), 72),
                                ft.Column(spacing=6, expand=True, controls=self.info_col.controls),
                            ],
                        ),
                        colors=GRADIENT_HEADER,
                        radius=RADIUS_XL,
                        padding=24,
                    ),
                    surface_card(
                        ft.Column(
                            spacing=14,
                            controls=[
                                ft.Text("Edit Profile", size=17, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                self.name_field,
                                self.location_field,
                                self.state_field,
                                primary_btn("Save Changes", on_click=self._save, width=float("inf"), icon=ft.icons.SAVE_OUTLINED),
                            ],
                        ),
                    ),
                    surface_card(
                        ft.Column(
                            spacing=12,
                            controls=[
                                ft.Text("Account", size=17, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                                outline_btn("Logout", on_click=self._logout, width=float("inf"), height=52, color=ERROR),
                            ],
                        ),
                        padding=20,
                    ),
                    ft.Container(height=8),
                ],
            ),
        )
        return page_scaffold(body, nav)
