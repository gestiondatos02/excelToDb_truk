import flet as ft
from typing import Callable, Optional
import pandas as pd
from datetime import datetime
from app.controllers.excel_reader import ExcelIntegration
from app.repository.crud_operations import ExcelCrudOperations
from app.models.dispatch_lines_csv_stagin import DispatchLinesCSVStaging
from app.models.odoo_budgets_csv_staging import OdooBudgetsCSVStaging

class ExcelImportView:
    def __init__(self, page: ft.Page):
        self.page = page
        self.selected_file_path: Optional[str] = None
        self.selected_sheet: Optional[str] = None
        self.selected_table: Optional[str] = None
        self.selected_year: Optional[str] = None
        self.selected_month: Optional[str] = None
        self.selected_day: Optional[str] = None
        self.on_file_selected: Optional[Callable] = None
        self.on_year_changed: Optional[Callable] = None
        self.on_month_changed: Optional[Callable] = None
        self.on_process_clicked: Optional[Callable] = None
        self.on_sheet_changed: Optional[Callable] = None
        self.on_delete_toggled: Optional[Callable] = None
        self.on_day_changed: Optional[Callable] = None
        
        # Componentes de la UI
        self._init_components()
    
    def _init_components(self):
        self.title = ft.Text(
            "Importacion de datos",
            size=30,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER
        )
        
        #selector de archivo
        self.file_picker = ft.FilePicker(on_result=self._on_file_picked)
        self.page.overlay.append(self.file_picker)
        
        self.select_file_button = ft.ElevatedButton(
            'Seleccionar Excel',
            icon=ft.Icons.UPLOAD_FILE,
            on_click=lambda _: self.file_picker.pick_files(
                allowed_extensions=["xlsx", "xls"],
                dialog_title="Seleccionar archivo excel"
            )
        )
        
        #selector de hoja de excel
        self.sheet_dropdown = ft.Dropdown(
            label="Hoja de Excel",
            options=[],
            width=200,
            on_change=self._on_sheet_change,
            disabled=True
        )
        
        # Selector de año
        self.year_dropdown = ft.Dropdown(
            label="Año",
            options=[
                ft.dropdown.Option(str(year)) 
                for year in range(datetime.now().year - 2, datetime.now().year + 2)
            ],
            on_change=self._on_year_change,
            width=200,
        )

        # Selector de mes
        self.month_dropdown = ft.Dropdown(
            label="Mes",
            options=[
                ft.dropdown.Option(month) 
                for month in [
                    "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
                    "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"
                ]
            ],
            width=200,
            on_change=self._on_month_change
        )

        #selector de tabla
        self.table_dropdown = ft.Dropdown(
            label="Tabla",
            options=[
                ft.dropdown.Option(table)
                for table in [
                    "odoo_budgets_csv_staging",
                    "dispatch_lines_csv_staging",
                ]
            ],
            on_change=self._on_table_change
        )
        
        # Selector de día
        self.day_dropdown = ft.Dropdown(
            label="Día",
            options=[
                ft.dropdown.Option(str(day))
                for day in range(1, 32)
            ],
            width=200,
            on_change=self._on_day_change
        )
        
        #Cassilla de verificacion para borrar datos
        self.delete_checkbox = ft.Checkbox(
            label="Borrar datos",
            value=True,
        )
        
        # Botón de procesar
        self.process_button = ft.ElevatedButton(
            "Procesar Excel",
            icon="play_arrow",
            on_click=self._on_process_click,
            disabled=False
        )

        # Texto de archivo seleccionado
        self.file_text = ft.Text(
            "Ningún archivo seleccionado",
            text_align=ft.TextAlign.CENTER
        )

        # Texto de estado
        self.status_text = ft.Text(
            "",
            text_align=ft.TextAlign.CENTER
        )

        # Indicador de progreso
        self.progress_ring = ft.ProgressRing(
            visible=False,
            width=30,
            height=30
        )
        
        self.modal = ft.AlertDialog(
            title=ft.Text("Hello"),
            content=ft.Text(f"You are notified!"),
            alignment=ft.alignment.center,
            title_padding=ft.padding.all(25),
            # No on_dismiss, so user cannot close by clicking outside or pressing ESC
            modal=True,  # Prevents closing by clicking outside
            actions=[
                ft.TextButton(
                    "Cerrar",
                    on_click=lambda e: self._close_modal()
                )
            ],
        )
        
        # Agregar el modal a la página
        self.page.overlay.append(self.modal)

    def _close_modal(self):
        self.modal.open = False
        self.progress_ring.visible = False
        self.page.update()

    def _on_process_click(self, e):
        
        try:
            
            self.progress_ring.visible=True
            self.page.update()
            
            file_path = self.selected_file_path
        
            table = self.table_dropdown.value
            if table ==  "dispatch_lines_csv_staging":
                model = DispatchLinesCSVStaging
            elif table ==  "odoo_budgets_csv_staging":
                model = OdooBudgetsCSVStaging
                
            sheet = self.sheet_dropdown.value
            
            anno = self.year_dropdown.value
            
            mes = self.month_dropdown.value
            
            dia = self.day_dropdown.value
            
            desde_dia = self.delete_checkbox.value
            
            crud_op = ExcelCrudOperations()
            excel_integration = ExcelIntegration(excel_path=file_path, table_name=table)
            
            excel_integration.reader(sheet=sheet)
            
            if desde_dia:
                crud_op.delete_by_period(table=table, model=model, anno=anno, mes=mes, dia=dia, desde_dia=desde_dia)
            
            # Llamar solo una vez y guardar el resultado
            result = excel_integration.upload_to_db(sheet=sheet)

            if result.get('status') == 'success':
                self.modal.title = "Éxito al subir la data"
                self.modal.content = ft.Text(result.get('message', 'Datos subidos correctamente.'), color=ft.Colors.GREEN)
            else:
                self.modal.title = "Error"
                self.modal.content = ft.Text(result.get('message', 'Ocurrió un error al subir los datos.'), color=ft.Colors.RED)

            self.modal.open = True
            self.page.update()
            
        except Exception as ex:
            
            self.modal.title = "Error critico"
            self.modal.content = ft.Text(f"Error: {ex}", color=ft.Colors.RED)
            print(ex)
            self.modal.open = True
            self.page.update()

    def _on_file_picked(self, e: ft.FilePickerResultEvent | None = None):
        if e and e.files:
            file = e.files[0]
            self.selected_file_path = file.path
            self.file_text.value = f"Archivo seleccionado: {file.name}"
            # Intentar leer nombres de hojas
            try:
                xls = pd.ExcelFile(self.selected_file_path)
                sheet_names = xls.sheet_names
                self.sheet_dropdown.options = [ft.dropdown.Option(name) for name in sheet_names]
                self.sheet_dropdown.disabled = False
                self.process_button.disabled = False
                if sheet_names:
                    first = sheet_names[0]
                    self.sheet_dropdown.value = first
                    self.selected_sheet = first
            except Exception as ex:
                self.status_text.value = f"Error leyendo hojas: {ex}"
                self.sheet_dropdown.options = []
                self.sheet_dropdown.disabled = True
                self.process_button.disabled = True
        else:
            self.selected_file_path = None
            self.file_text.value = "Ningún archivo seleccionado"
            self.sheet_dropdown.options = []
            self.sheet_dropdown.disabled = True
        self.page.update()

    def _on_sheet_change(self, e):
        self.selected_sheet = self.sheet_dropdown.value
        self.status_text.value = f"Hoja seleccionada: {self.selected_sheet}" if self.selected_sheet else ""
        self.page.update()

    def _on_table_change(self, e):
        self.selected_table = self.table_dropdown.value
        return self.selected_table

    def _on_year_change(self, e):
        self.selected_year = self.year_dropdown.value
        return self.selected_year
    
    def _on_month_change(self, e):
        self.selected_month = self.month_dropdown.value
        return self.selected_month
    
    def _on_day_change(self, e):
        self.selected_day = self.day_dropdown.value
        return self.selected_day


        
    def build(self) -> ft.Column:
        """Contruccion y retorna la interfaz completa"""
        
        return ft.Column(
            controls=[
                self.title,
                ft.Divider(),
                
                ft.Container(
                    content=ft.Row(
                        controls=[
                            self.year_dropdown,
                            self.month_dropdown,
                            self.day_dropdown
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    padding=10
                ),
                
                #Espacio
                ft.Container(height=20),
                
                # Botón de selección de archivo
                ft.Container(
                    content=self.select_file_button,
                    alignment=ft.alignment.center
                ),
                
                # Selector de hoja
                ft.Container(
                    content= ft.Row(
                        controls=[
                            self.sheet_dropdown,
                             self.table_dropdown
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    padding=10
                ),
                
                
                # Casilla de borrado
                ft.Container(
                    content=self.delete_checkbox,
                    alignment=ft.alignment.center,
                    padding=10
                ),
                
                # Espacio
                ft.Container(height=20),
                
                # Botones
                ft.Container(
                    content=ft.Row(
                        controls=[
                            self.process_button,
                            self.progress_ring
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    padding=10
                ),
                
                # Espacio
                ft.Container(height=10),
                
                # Textos de estado
                ft.Container(
                    content=ft.Column(
                        controls=[
                            self.file_text,
                            self.status_text
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                    ),
                    padding=10
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20
        )
