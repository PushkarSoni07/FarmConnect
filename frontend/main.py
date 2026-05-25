import flet as ft
from components.app_shell import build_app_shell
from screens.welcome import WelcomeScreen
from screens.login import LoginScreen
from screens.register import RegisterScreen
from screens.farmer_dashboard import FarmerDashboardScreen
from screens.buyer_dashboard import BuyerDashboardScreen
from screens.add_product import AddProductScreen
from screens.my_products import MyProductsScreen
from screens.incoming_orders import IncomingOrdersScreen
from screens.my_orders import MyOrdersScreen
from screens.profile import ProfileScreen
from theme import SOFT_BG, FONT, PRIMARY, TEXT_PRIMARY


def main(page: ft.Page):
    try:
        page.title = "FarmConnect"
        page.theme_mode = ft.ThemeMode.LIGHT
        page.padding = 0
        page.bgcolor = SOFT_BG
        page.fonts = {
            FONT: "https://fonts.gstatic.com/s/outfit/v11/QGYyz_MVcBeNP4NjuGObqx1XmO1I4TC1C4G-EiAou6Y.woff2"
        }
        page.theme = ft.Theme(font_family=FONT, color_scheme_seed=PRIMARY)
    except Exception as setup_ex:
        print(f"Error during Flet page configuration: {setup_ex}")

    content_area = ft.Container(expand=True)
    app_shell = build_app_shell(page, content_area)

    def navigate_to(screen_name, **kwargs):
        try:
            user = kwargs.get("user")
            product = kwargs.get("product") or kwargs.get("data")

            # Route selection
            if screen_name == "welcome":
                content = WelcomeScreen(page, navigate_to).build()
            elif screen_name == "login":
                content = LoginScreen(page, navigate_to).build()
            elif screen_name == "register":
                content = RegisterScreen(page, navigate_to).build()
            elif screen_name in ("farmer_dashboard", "farmer_home"):
                content = FarmerDashboardScreen(page, navigate_to, user).build()
            elif screen_name == "buyer_home":
                from screens.marketplace import MarketplaceScreen
                content = MarketplaceScreen(page, navigate_to, user).build()
            elif screen_name == "buyer_dashboard":
                content = BuyerDashboardScreen(page, navigate_to, user).build()
            elif screen_name == "add_product":
                content = AddProductScreen(page, navigate_to, user).build()
            elif screen_name == "my_products":
                content = MyProductsScreen(page, navigate_to, user).build()
            elif screen_name == "incoming_orders":
                content = IncomingOrdersScreen(page, navigate_to, user).build()
            elif screen_name == "marketplace":
                from screens.marketplace import MarketplaceScreen
                content = MarketplaceScreen(page, navigate_to, user).build()
            elif screen_name == "product_detail":
                from screens.product_detail import ProductDetailScreen
                content = ProductDetailScreen(
                    page, navigate_to, kwargs.get("user"), kwargs.get("product") or kwargs.get("data")
                ).build()
            elif screen_name == "my_orders":
                content = MyOrdersScreen(page, navigate_to, user).build()
            elif screen_name == "profile":
                content = ProfileScreen(page, navigate_to, user).build()
            else:
                content = WelcomeScreen(page, navigate_to).build()

            if content is None:
                raise ValueError(f"Screen build returned None for '{screen_name}'")

            content_area.content = content
            if not page.controls or page.controls[0] != app_shell:
                page.controls.clear()
                page.add(app_shell)
            else:
                content_area.update()

        except Exception as screen_ex:
            import traceback
            traceback.print_exc()

            # Render a visible diagnostic screen inside content_area
            content_area.content = ft.Container(
                alignment=ft.alignment.center,
                padding=20,
                bgcolor=SOFT_BG,
                expand=True,
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=16,
                    controls=[
                        ft.Icon(ft.icons.ERROR_ROUNDED, color=ft.colors.RED, size=64),
                        ft.Text("Application Rendering Error", size=24, color=TEXT_PRIMARY, weight=ft.FontWeight.BOLD),
                        ft.Text(f"Failed to load screen: {screen_name}", size=16, color=TEXT_PRIMARY),
                        ft.Text(f"Exception: {screen_ex}", size=14, color=ft.colors.RED_700),
                        ft.Container(
                            bgcolor="#F1F5F9",
                            padding=12,
                            border_radius=8,
                            content=ft.Text(
                                traceback.format_exc(),
                                size=11,
                                font_family="monospace",
                                color="#334155"
                            )
                        ),
                        ft.ElevatedButton(
                            "Retry Welcome Screen",
                            on_click=lambda e: navigate_to("welcome")
                        )
                    ]
                )
            )
            if not page.controls or page.controls[0] != app_shell:
                page.controls.clear()
                page.add(app_shell)
            else:
                content_area.update()

    try:
        navigate_to("welcome")
    except Exception as start_ex:
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=8080)
