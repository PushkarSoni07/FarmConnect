import flet as ft
import requests
from api.client import set_token
from components.snackbar import show_snack
from theme import (
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    logo_widget,
    glass_card,
    text_field,
    primary_btn,
    loading_ring,
)
from components.app_shell import responsive_width


class LoginScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to

        self.phone = text_field("Phone Number", "10-digit mobile", ft.icons.PHONE_ANDROID_ROUNDED, prefix_text="+91 ")
        self.password = text_field("Password", "Your password", ft.icons.LOCK_OUTLINE_ROUNDED, password=True)
        self.loading = loading_ring(False, 28)
        self.login_btn = primary_btn("Sign In", on_click=self.handle_login, height=54)

    def show_custom_snackbar(self, message: str, success: bool = True):
        sb = ft.SnackBar(
            content=ft.Text(message),
            bgcolor="green" if success else "red"
        )
        self.page.snack_bar = sb
        sb.open = True
        self.page.update()

    def _set_loading(self, value: bool):
        self.loading.visible = value
        self.login_btn.disabled = value
        self.phone.disabled = value
        self.password.disabled = value
        self.page.update()

    def handle_login(self, event):
        print("Login clicked")
        phone = (self.phone.value or "").strip()
        password = self.password.value or ""

        # Strip any +91 prefix
        if phone.startswith("+91 "):
            phone = phone.replace("+91 ", "")
        elif phone.startswith("+91"):
            phone = phone.replace("+91", "")

        # Field validation
        if not phone or not password:
            print("Validation failed: empty credentials")
            self.show_custom_snackbar("Please enter phone and password", success=False)
            return

        self._set_loading(True)
        print("Sending request")

        def perform_login():
            try:
                response = requests.post(
                    "http://localhost:8000/api/login",
                    json={"phone": phone, "password": password},
                    timeout=10,
                )
                print("Response received")

                if response.status_code == 200:
                    print("Login successful!")
                    data = response.json()
                    user_data = data.get("user") or {}
                    user_data["token"] = data.get("access_token")

                    if user_data.get("token"):
                        set_token(user_data["token"])
                    if "id" not in user_data and "_id" in user_data:
                        user_data["id"] = user_data["_id"]

                    self.show_custom_snackbar("Login successful", success=True)
                    self._set_loading(False)

                    role = user_data.get("role")
                    if role == "farmer":
                        print("Navigating to farmer dashboard...")
                        self.navigate_to("farmer_home", user=user_data)
                    else:
                        print("Navigating to buyer marketplace...")
                        self.navigate_to("buyer_home", user=user_data)
                else:
                    try:
                        err_msg = response.json().get("detail", "Login failed")
                    except Exception:
                        err_msg = response.text or "Login failed"
                    print(f"Login failed with status {response.status_code}: {err_msg}")
                    self.show_custom_snackbar(str(err_msg), success=False)
                    self._set_loading(False)

            except requests.exceptions.ConnectionError as conn_err:
                print(f"Connection error: {conn_err}")
                self.show_custom_snackbar("Cannot connect to backend server", success=False)
                self._set_loading(False)
            except Exception as ex:
                print(f"Unexpected login error: {ex}")
                self.show_custom_snackbar(f"Login failed: {ex}", success=False)
                self._set_loading(False)

        import threading
        threading.Thread(target=perform_login, daemon=True).start()


    def build(self):
        w = responsive_width(self.page, 420)

        self.phone.width = w - 56
        self.password.width = w - 56
        self.login_btn.width = w - 56

        card = glass_card(
            ft.Column(
                spacing=20,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.IconButton(
                                icon=ft.icons.ARROW_BACK_IOS_NEW_ROUNDED,
                                icon_color=TEXT_PRIMARY,
                                on_click=lambda e: self.navigate_to("welcome"),
                            ),
                            ft.Text("Sign In", size=22, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                            ft.Container(width=48),
                        ],
                    ),
                    logo_widget(64),
                    ft.Text("Welcome back", size=24, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                    ft.Text("Sign in to your FarmConnect account", size=14, color=TEXT_SECONDARY),
                    self.phone,
                    self.password,
                    ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[self.loading]),
                    self.login_btn,
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Text("New here? ", size=13, color=TEXT_SECONDARY),
                            ft.TextButton(
                                "Create account",
                                on_click=lambda e: self.navigate_to("register"),
                                style=ft.ButtonStyle(color=TEXT_PRIMARY),
                            ),
                        ],
                    ),
                ],
            ),
            width=w,
        )

        return ft.Container(
            expand=True,
            bgcolor=SOFT_BG,
            alignment=ft.alignment.center,
            content=card,
        )
