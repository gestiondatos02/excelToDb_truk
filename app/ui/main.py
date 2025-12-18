import flet as ft
try:
    from app.ui.views.excel_to_db_view import ExcelImportView
except ModuleNotFoundError:
    import os, sys
    CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
    APP_DIR = os.path.dirname(CURRENT_DIR)
    PROJECT_ROOT = os.path.dirname(APP_DIR)
    for p in (APP_DIR, PROJECT_ROOT):
        if p not in sys.path:
            sys.path.append(p)
    from ui.views.excel_to_db_view import ExcelImportView

def main(page: ft.Page):
    page.title = 'Excel to Database'
    page.theme_mode= ft.ThemeMode.SYSTEM
    page.padding = 20
    page.window_full_screen = True
    # Establece el ícono de la app (favicon y window icon)
    page.favicon = "app/assets/icon.ico"  # Favicon para la pestaña del navegador
    page.window_icon = "app/assets/icon.ico"  # Ícono de la ventana de la app

    excel_to_database_view = ExcelImportView(page)
    content = ft.Container(excel_to_database_view.build())
    
    def handle_route_change(e):
        # En este momento solo hay una vista, así que reconstruimos el contenido
        content.content = excel_to_database_view.build()
        page.update()
            
    
    navigation = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        destinations=[
            ft.NavigationRailDestination(
                icon = ft.Icons.UPLOAD_FILE,
                selected_icon = "upload_file",
                label="Upload file"
            )
        ],
        on_change=handle_route_change
    )
    
    page.add(
        ft.Row([
            navigation,
            ft.VerticalDivider(width=1),
            content
        ], expand=True)
    )


if __name__ == "__main__":
    ft.app(target=main)