import flet as ft
import requests
from api.client import set_token
from components.snackbar import show_snack
from theme import (
    PRIMARY,
    SOFT_BG,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    CARD_BG,
    BORDER,
    glass_card,
    text_field,
    primary_btn,
    loading_ring,
)
from components.app_shell import responsive_width

INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Puducherry",
]


class RegisterScreen:
    def __init__(self, page: ft.Page, navigate_to, user=None):
        self.page = page
        self.navigate_to = navigate_to
        self.role_value = "farmer"
        self._farmer_card = None
        self._buyer_card = None

        self.name = text_field("Full Name", "Your name", ft.icons.PERSON_OUTLINE_ROUNDED)
        self.phone = text_field("Phone", "10-digit number", ft.icons.PHONE_ANDROID_ROUNDED, prefix_text="+91 ")
        self.password = text_field("Password", "Min 6 characters", ft.icons.LOCK_OUTLINE_ROUNDED, password=True)
        self.confirm_password = text_field("Confirm Password", "Repeat password", ft.icons.LOCK_OUTLINE_ROUNDED, password=True)
        self.location = text_field("City / Village", "Your location", ft.icons.LOCATION_ON_OUTLINED)
        self.state = ft.Dropdown(
            label="State",
            options=[ft.dropdown.Option(s) for s in INDIAN_STATES],
            border_radius=14,
            focused_border_color=PRIMARY,
            border_color=BORDER,
        )
        self.loading = loading_ring(False, 28)
        self.submit_btn = primary_btn("Create Account", on_click=self.handle_register, height=54)

    def show_custom_snackbar(self, message: str, success: bool = True):
        sb = ft.SnackBar(
            content=ft.Text(message),
            bgcolor="green" if success else "red"
        )
        self.page.snack_bar = sb
        sb.open = True
        self.page.update()

    def _set_loading(self, v: bool):
        self.loading.visible = v
        self.submit_btn.disabled = v
        for f in [self.name, self.phone, self.password, self.confirm_password, self.location, self.state]:
            f.disabled = v
        self.page.update()

    def handle_register(self, event):
        print("Register clicked")
        name = (self.name.value or "").strip()
        phone = (self.phone.value or "").strip()
        password = self.password.value or ""
        confirm_password = self.confirm_password.value or ""
        city = (self.location.value or "").strip()
        state = self.state.value
        selected_role = self.role_value

        # Strip any +91 prefix
        if phone.startswith("+91 "):
            phone = phone.replace("+91 ", "")
        elif phone.startswith("+91"):
            phone = phone.replace("+91", "")

        # Field validation
        if not all([name, phone, password, confirm_password, city, state]):
            print("Validation failed: empty fields")
            self.show_custom_snackbar("Please fill in all fields", success=False)
            return

        if password != confirm_password:
            print("Validation failed: passwords do not match")
            self.show_custom_snackbar("Passwords do not match", success=False)
            return

        if len(password) < 6:
            print("Validation failed: password too short")
            self.show_custom_snackbar("Password must be at least 6 characters", success=False)
            return

        if not phone.isdigit() or len(phone) != 10:
            print("Validation failed: phone format invalid")
            self.show_custom_snackbar("Phone must be exactly 10 digits", success=False)
            return

        self._set_loading(True)
        print("Sending request")

        def perform_register():
            try:
                response = requests.post(
                    "http://localhost:8000/api/register",
                    json={
                        "name": name,
                        "phone": phone,
                        "password": password,
                        "role": selected_role,
                        "location": city,
                        "state": state
                    },
                    timeout=10,
                )
                print("Response received")

                if response.status_code in (200, 201):
                    print("Registration successful!")
                    self.show_custom_snackbar("Registration successful", success=True)
                    self._set_loading(False)
                    # Successful registration redirects to the login screen
                    self.navigate_to("login")
                else:
                    try:
                        err_msg = response.json().get("detail", "Registration failed")
                    except Exception:
                        err_msg = response.text or "Registration failed"
                    print(f"Registration failed with status {response.status_code}: {err_msg}")
                    self.show_custom_snackbar(str(err_msg), success=False)
                    self._set_loading(False)

            except requests.exceptions.ConnectionError as conn_err:
                print(f"Connection error: {conn_err}")
                self.show_custom_snackbar("Cannot connect to backend server", success=False)
                self._set_loading(False)
            except Exception as ex:
                print(f"Unexpected registration error: {ex}")
                self.show_custom_snackbar(f"Registration failed: {ex}", success=False)
                self._set_loading(False)

        import threading
        threading.Thread(target=perform_register, daemon=True).start()


    def _role_card(self, value, emoji, label, subtitle):
        selected = self.role_value == value

        def on_tap(e, role=value):
            self.role_value = role
            self._farmer_card.border = ft.border.all(2, PRIMARY if role == "farmer" else BORDER)
            self._farmer_card.bgcolor = SOFT_BG if role == "farmer" else CARD_BG
            self._buyer_card.border = ft.border.all(2, PRIMARY if role == "buyer" else BORDER)
            self._buyer_card.bgcolor = SOFT_BG if role == "buyer" else CARD_BG
            self.page.update()

        card = ft.Container(
            expand=True,
            height=108,
            padding=14,
            border_radius=18,
            bgcolor=SOFT_BG if selected else CARD_BG,
            border=ft.border.all(2, PRIMARY if selected else BORDER),
            on_click=on_tap,
            ink=True,
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=6,
                controls=[
                    ft.Text(emoji, size=28),
                    ft.Text(label, size=14, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                    ft.Text(subtitle, size=11, color=TEXT_SECONDARY, text_align=ft.TextAlign.CENTER),
                ],
            ),
        )
        if value == "farmer":
            self._farmer_card = card
        else:
            self._buyer_card = card
        return card

    def build(self):
        w = responsive_width(self.page, 440)
        fw = w - 56
        for f in [self.name, self.phone, self.password, self.confirm_password, self.location]:
            f.width = fw
        self.state.width = fw
        self.submit_btn.width = fw

        return ft.Container(
            expand=True,
            bgcolor=SOFT_BG,
            content=ft.ListView(
                padding=16,
                controls=[
                    glass_card(
                        ft.Column(
                            spacing=16,
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.IconButton(ft.icons.ARROW_BACK_IOS_NEW_ROUNDED, icon_color=TEXT_PRIMARY, on_click=lambda e: self.navigate_to("welcome")),
                                        ft.Text("Create Account", size=22, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY, expand=True),
                                    ],
                                ),
                                ft.Text("Join India's farm-to-table revolution 🌱", size=14, color=TEXT_SECONDARY),
                                ft.Text("I am a...", size=15, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                                ft.Row(spacing=12, controls=[self._role_card("farmer", "🌾", "Farmer", "Sell produce"), self._role_card("buyer", "🛒", "Buyer", "Buy fresh")]),
                                self.name, self.phone, self.password, self.confirm_password, self.location, self.state,
                                ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[self.loading]),
                                self.submit_btn,
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.CENTER,
                                    controls=[
                                        ft.Text("Have an account? ", size=13, color=TEXT_SECONDARY),
                                        ft.TextButton("Sign in", on_click=lambda e: self.navigate_to("login"), style=ft.ButtonStyle(color=PRIMARY)),
                                    ],
                                ),
                            ],
                        ),
                        width=w,
                    ),
                ],
            ),
        )
