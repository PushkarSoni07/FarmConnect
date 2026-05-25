import flet as ft
from theme import DARK_GREEN, SOFT_BG, card_shadow, MAX_CONTENT_WIDTH


def responsive_width(page: ft.Page, max_width: int = MAX_CONTENT_WIDTH, min_width: int = 280, side_margin: int = 32) -> int:
    try:
        win_w = getattr(page, "window_width", None) or getattr(page, "width", None) or max_width
        return min(max_width, max(min_width, int(win_w) - side_margin))
    except Exception:
        return max_width


def build_app_shell(page: ft.Page, content: ft.Control) -> ft.Container:
    try:
        try:
            win_w = getattr(page, "window_width", None) or 480
            is_mobile = win_w < 720
        except Exception:
            is_mobile = True

        frame_width = None if is_mobile else MAX_CONTENT_WIDTH

        # Fallback for empty or invalid content
        if content is None:
            content = ft.Container(
                alignment=ft.alignment.center,
                content=ft.Text("Welcome to FarmConnect (Content is empty)", color=DARK_GREEN)
            )

        # Wrap content in a Stack to overlay the 'APP LOADED' confirmation label
        wrapped_content = ft.Stack(
            expand=True,
            controls=[
                content,
                ft.Container(
                    bottom=8,
                    right=12,
                    bgcolor="#FFFFFFB3",
                    padding=ft.padding.symmetric(horizontal=8, vertical=4),
                    border_radius=6,
                    border=ft.border.all(1, "#E2E8F0"),
                    content=ft.Text(
                        "APP LOADED",
                        size=9,
                        weight=ft.FontWeight.BOLD,
                        color="#16A34A",
                    ),
                ),
            ]
        )

        return ft.Container(
            expand=True,
            gradient=ft.LinearGradient(
                begin=ft.alignment.top_center,
                end=ft.alignment.bottom_center,
                colors=["#14532D", "#166534", SOFT_BG],
            ),
            padding=ft.padding.symmetric(horizontal=0 if is_mobile else 24, vertical=0 if is_mobile else 16),
            content=ft.Row(
                expand=True,
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=frame_width,
                        expand=is_mobile,
                        bgcolor="#FFFFFF",
                        border_radius=24 if not is_mobile else 0,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                        shadow=card_shadow() if not is_mobile else None,
                        content=wrapped_content,
                    ),
                ],
            ),
        )
    except Exception as e:
        print(f"Error in build_app_shell: {e}")
        import traceback
        traceback.print_exc()
        return ft.Container(
            expand=True,
            bgcolor=SOFT_BG,
            content=content if content else ft.Text(f"Shell Error: {e}", color="red")
        )

