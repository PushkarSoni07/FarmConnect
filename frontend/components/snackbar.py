import flet as ft
from theme import PRIMARY, ERROR, SUCCESS


def show_snack(page: ft.Page, message: str, color: str = None, success: bool = True):
    if color and color in (ERROR, "#D7263D", "red"):
        is_ok = False
        bg = ERROR
    elif color:
        is_ok = color in (PRIMARY, SUCCESS, "#16A34A", "#2D6A4F")
        bg = color
    else:
        is_ok = success
        bg = PRIMARY if is_ok else ERROR
    icon = ft.icons.CHECK_CIRCLE_ROUNDED if is_ok else ft.icons.ERROR_OUTLINE_ROUNDED
    sb = ft.SnackBar(
        content=ft.Row(
            spacing=12,
            controls=[
                ft.Icon(icon, color="#FFFFFF", size=20),
                ft.Text(message, size=14, weight=ft.FontWeight.W_500, color="#FFFFFF", expand=True),
            ],
        ),
        bgcolor=bg,
        open=True,
        duration=3800,
    )
    page.snack_bar = sb
    page.update()
