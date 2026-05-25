import flet as ft
from theme import (
    PRIMARY,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    CARD_BG,
    BORDER,
    STATUS_COLORS,
    card_shadow,
    primary_btn,
    section_title,
    loading_ring,
    status_badge,
)

__all__ = [
    "STATUS_COLORS",
    "status_badge",
    "empty_state",
    "screen_header",
    "loading_row",
]


def empty_state(
    emoji: str,
    title: str,
    subtitle: str = "",
    action_label: str = None,
    on_action=None,
) -> ft.Container:
    controls = [
        ft.Container(
            width=72,
            height=72,
            border_radius=36,
            bgcolor="#ECFDF5",
            content=ft.Text(emoji, size=36, text_align=ft.TextAlign.CENTER),
            alignment=ft.alignment.center,
        ),
        ft.Text(title, size=20, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
    ]
    if subtitle:
        controls.append(
            ft.Text(subtitle, size=14, color=TEXT_SECONDARY, text_align=ft.TextAlign.CENTER)
        )
    if action_label and on_action:
        controls.append(primary_btn(action_label, on_click=on_action, width=200))
    return ft.Container(
        padding=48,
        border_radius=24,
        bgcolor=CARD_BG,
        border=ft.border.all(1, BORDER),
        shadow=card_shadow(),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=16,
            controls=controls,
        ),
    )


def screen_header(
    title: str,
    on_back=None,
    on_refresh=None,
    subtitle: str = None,
    light: bool = False,
    trailing=None,
) -> ft.Container:
    text_color = "#FFFFFF" if light else TEXT_PRIMARY
    sub_color = "#FFFFFFCC" if light else TEXT_SECONDARY
    icon_color = "#FFFFFF" if light else TEXT_PRIMARY

    left = []
    if on_back:
        left.append(
            ft.IconButton(
                icon=ft.icons.ARROW_BACK_IOS_NEW_ROUNDED,
                icon_color=icon_color,
                icon_size=20,
                on_click=on_back,
            )
        )
    title_col = [
        ft.Text(title, size=24, weight=ft.FontWeight.BOLD, color=text_color),
    ]
    if subtitle:
        title_col.append(ft.Text(subtitle, size=13, color=sub_color))
    left.append(ft.Column(spacing=2, tight=True, controls=title_col))

    right = []
    if on_refresh:
        right.append(
            ft.IconButton(
                icon=ft.icons.REFRESH_ROUNDED,
                icon_color=icon_color,
                on_click=on_refresh,
            )
        )
    if trailing:
        right.append(trailing)

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=8, vertical=4),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(spacing=4, controls=left, expand=True),
                ft.Row(spacing=0, controls=right),
            ],
        ),
    )


def loading_row(loading_control, action_loading=None):
    controls = [loading_control]
    if action_loading:
        controls.append(action_loading)
    return ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=16, controls=controls)
