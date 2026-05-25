import flet as ft
from theme import PRIMARY, SOFT_BG, BORDER


def _nav_bar(current_index: int, on_change, destinations):
    return ft.NavigationBar(
        selected_index=current_index,
        on_change=lambda e: on_change(e.control.selected_index),
        bgcolor="#FFFFFF",
        elevation=12,
        height=72,
        indicator_color=SOFT_BG,
        label_behavior=ft.NavigationBarLabelBehavior.ALWAYS_SHOW,
        destinations=destinations,
    )


def farmer_nav_bar(page: ft.Page, current_index: int, on_change):
    return _nav_bar(
        current_index,
        on_change,
        [
            ft.NavigationDestination(icon=ft.icons.DASHBOARD_OUTLINED, selected_icon=ft.icons.DASHBOARD_ROUNDED, label="Dashboard"),
            ft.NavigationDestination(icon=ft.icons.INVENTORY_2_OUTLINED, selected_icon=ft.icons.INVENTORY_2_ROUNDED, label="Products"),
            ft.NavigationDestination(icon=ft.icons.INBOX_OUTLINED, selected_icon=ft.icons.INBOX_ROUNDED, label="Orders"),
            ft.NavigationDestination(icon=ft.icons.PERSON_OUTLINE_ROUNDED, selected_icon=ft.icons.PERSON_ROUNDED, label="Profile"),
        ],
    )


def buyer_nav_bar(page: ft.Page, current_index: int, on_change):
    return _nav_bar(
        current_index,
        on_change,
        [
            ft.NavigationDestination(icon=ft.icons.HOME_OUTLINED, selected_icon=ft.icons.HOME_ROUNDED, label="Home"),
            ft.NavigationDestination(icon=ft.icons.STOREFRONT_OUTLINED, selected_icon=ft.icons.STOREFRONT_ROUNDED, label="Shop"),
            ft.NavigationDestination(icon=ft.icons.RECEIPT_LONG_OUTLINED, selected_icon=ft.icons.RECEIPT_LONG_ROUNDED, label="Orders"),
            ft.NavigationDestination(icon=ft.icons.PERSON_OUTLINE_ROUNDED, selected_icon=ft.icons.PERSON_ROUNDED, label="Profile"),
        ],
    )
