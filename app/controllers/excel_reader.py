import pandas as pd
import os

from sqlalchemy import Table
from app.repository.crud_operations import ExcelCrudOperations
from app.models.odoo_budgets_csv_staging import OdooBudgetsCSVStaging
from app.models.dispatch_lines_csv_stagin import DispatchLinesCSVStaging



class ExcelIntegration:
    def __init__(self, excel_path: str, table_name: str):
        self.excel_path = excel_path
        self.table_name = table_name
        self.columnas_budgets = {
            'Conceptos': 'concepto',
            'Contacto': 'contacto',
            'Descripción': 'descripcion',
            'Fecha': 'fecha',
            'Gerencias': 'gerencias',
            'Importe': 'importe',
            'Importe $': 'importe_dolar',
            'Ref.': 'ref',
            'Sub-Concepto': 'sub_concepto',
            'Sucursales': 'sucursales',
            'Empresa/Ciudad': 'empresa_ciudad',
        }
        
        self.columnas_despachos =  {
            'SUCURSAL': 'sucursal',
            'RIF EMPRESA': 'rif_empresa',
            'EMPRESA': 'empresa',
            'SUPERVISOR': 'supervisor',
            'CODIGO VENDEDOR': 'codigo_vendedor',
            'VENDEDOR': 'vendedor',
            'ESTADO GEOGRAFICO': 'estado_geografico',
            'ZONA GEOGRAFICA': 'zona_geografica',
            'ID CLIENTE': 'id_cliente',
            'RIF CLIENTE': 'rif_cliente',
            'CLIENTE': 'cliente',
            'TIPO CLIENTE': 'tipo_cliente',
            'CANAL DE CONSUMO': 'canal_consumo',
            'TIPO DE DOCUMENTO': 'tipo_documento',
            'NRO. DCMTO': 'nro_documento',
            'FECHA DCMTO.': 'fecha_documento', #
            'NRO. CONTROL': 'nro_control',
            'NRO. PEDIDO': 'nro_pedido',
            'FEC. PEDIDO': 'fecha_pedido', #
            'ESTATUS DOCUMENTO': 'estatus_documento',
            'DESPACHO': 'despacho',
            'FEC. CONSOLIDACION CARGA': 'fec_cons_carga',
            'MARCA': 'marca',
            'LINEA': 'linea',
            '0': 'linea_secundaria',
            'SKU': 'sku',
            'ARTICULO': 'articulo',
            'CANTIDAD BULTOS': 'cantidad_bultos',
            'MEDIDA PRESENTACION': 'medida_presentacion',
            'CANTIDAD PAQUETES': 'cantidad_paquetes',
            'PESO EN KILOS': 'peso_en_kilos',
            'KILOS ANULADOS': 'kilos_anulados',
            'TOTAL KILOS': 'total_kilos',
            'PRECIO DETAL': 'precio_detal',
            'MONTO SKU': 'monto_sku',
            'PORCENTAJE DE DESCUENTO': 'porcentaje_descuento',
            'DESCUENTO': 'descuento',
            'TOTAL IMPUESTO': 'total_impuesto',
            'TOTAL NETO': 'total_neto',
            '% DCTO': 'dcto_in_procentaje',
            'DCTO $': 'dcto_in_dolars',
            'TOTAL - DCTO': 'tota_dcto',
            'CANT BULTO': 'cant_bulto',
            'CAJAS': 'cajas',
            'ACTIVACION': 'activacion',
            'MARCA2': 'marca_2',
            'LINEA3': 'linea_3',
            'CONCEPTO DE NC': 'concepto_de_nc',
            'RIFDOC': 'rif_doc',
            'MARCA 1': 'marca_3',
        }
        

    def _rename_columns(self, data: pd.DataFrame):
        # Verificar que existen todos los campos requeridos antes de renombrar
        if self.table_name == 'dispatch_lines_csv_staging':
            required_columns = list(self.columnas_despachos.keys())
        else:
            required_columns = list(self.columnas_budgets.keys())

        missing_columns = [col for col in required_columns if col not in data.columns]
        if missing_columns:
            raise ValueError(f"Faltan las siguientes columnas requeridas en el archivo Excel: {missing_columns}")


        
        if self.table_name == 'dispatch_lines_csv_staging':
            data['FECHA DCMTO.'] = data['FECHA DCMTO.']. astype(str)
            data['FEC. PEDIDO'] = data['FEC. PEDIDO'].astype(str)
            data = data.rename(columns=self.columnas_despachos)

            return data
        
        elif self.table_name == 'odoo_budgets_csv_staging':
            data = data.rename(columns = self.columnas_budgets)
            return data
        

    def reader(self, sheet):
        try:
            # Validar que la tabla sea una de las permitidas
            valid_tables = ["dispatch_lines_csv_staging", "odoo_budgets_csv_staging"]
            if self.table_name not in valid_tables:
                return {
                    'status': 'error',
                    'message': f"Tabla '{self.table_name}' no soportada. Debe ser una de: {valid_tables}",
                    'errors': [],
                    'warnings': []
                }

            if not os.path.exists(self.excel_path):
                return {
                    'status': 'error',
                    'message': f'Excel file {self.excel_path} no encontrado',
                    'errors': [],
                    'warnings': []
                }

            
            data = pd.read_excel(self.excel_path, sheet_name=sheet, header=0)
            
            df = self._rename_columns(data)
            
            df = df.fillna(0)

            # Verificar si el DataFrame está vacío
            if df.empty:
                return {
                    'status': 'error',
                    'message': 'El archivo Excel está vacío',
                    'errors': ['El archivo Excel está vacío'],
                    'warnings': []
                }

            records = df.to_dict(orient="records")

            excel_op = ExcelCrudOperations()
            validation_result = excel_op.validate_data(records=records, table=self.table_name)

            # Asegurar que siempre existan las claves 'errors' y 'warnings'
            errors = validation_result.get('errors', [])
            warnings = validation_result.get('warnings', [])

            if errors:
                return {
                    'status': 'error',
                    'errors': errors,
                    'warnings': warnings,
                    'data': records
                }
            elif warnings:
                return {
                    'status': 'warning',
                    'data': records,
                    'warnings': warnings,
                    'errors': []
                }
            else:
                return {
                    'status': 'success',
                    'data': records,
                    'errors': [],
                    'warnings': []
                }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e),
                'errors': [str(e)],
                'warnings': []
            }

        
    def upload_to_db(self, sheet):
        if self.table_name == "dispatch_lines_csv_staging":
            model = DispatchLinesCSVStaging
        elif self.table_name == "odoo_budgets_csv_staging":
            model = OdooBudgetsCSVStaging

        try:
            reader = self.reader(sheet=sheet)
            if reader['status'] == 'error':
                return {
                    'status': 'error',
                    'message': reader.get('message', 'There are errors in the data'),
                    'errors': reader.get('errors', []),
                    'warnings': reader.get('warnings', [])
                }

            from sqlalchemy.inspection import inspect
            model_columns = set(c_attr.key for c_attr in inspect(model).mapper.column_attrs)

            filtered_records = []
            for record in reader['data']:
                filtered_record = {k: v for k, v in record.items() if k in model_columns}
                filtered_records.append(filtered_record)

            uploader = ExcelCrudOperations()
            try:
                uploader.bulk_create(records=filtered_records, model_class=model)
                return {'status': 'success', 'message': 'Data uploaded'}
            except Exception as db_exc:
                # Captura errores de la base de datos y los muestra claramente
                import traceback
                tb = traceback.format_exc()
                return {
                    'status': 'error',
                    'message': f'Error al subir a la base de datos: {db_exc}',
                    'errors': [str(db_exc), tb],
                    'warnings': []
                }

        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            return {
                'status': 'error',
                'message': f'Error general: {e}',
                'errors': [str(e), tb],
                'warnings': []
            }
        
# if __name__ == "__main__":
#     despachos_path = r"C:\Users\dadriani\Documents\despachos.xlsx"
#     ventas_path = r"C:\Users\dadriani\Documents\ventas.xlsx"
#     db_clientes = r"C:\Users\dadriani\Desktop\CLIENTES GEOLOCALIZADOS (1).xlsx"
#     db_cobranza = r"C:\Users\dadriani\Desktop\COBRANZAS AL 23092025.xlsx"
    
#     t_despachos = "excel_db_despachos"
#     t_ventas = "excel_db_ventas"
#     t_clientes = "excel_clientes_odoo"
#     t_cobranza = "excel_db_cobranza"
    
#     d_sheet = 'DESPACHOS REALIZADOS'
#     v_sheet = "DESPACHOS"
#     c_sheet = 'Sheet1'
#     co_sheet = 'COBRANZAS'
    
#     despachos_model = ExcelBdDespachos
#     ventas_model = ExcelBdVentas
#     clientes_model = ExcelClientesOdoo
#     cobranzas_model = ExcelDbCobranza
    
#     anno = 2025
#     mes = '09'
#     dia = '02'
#     desde_dia = True
    
#     crud_op = ExcelCrudOperations()
#     integration = ExcelIntegration(excel_path=db_cobranza, table_name=t_cobranza)
#     # print(integration.reader(sheet=co_sheet))
    
#     # crud_op.delete_by_period(table=t_ventas, model=despachos_model, anno = anno, mes = mes, dia = dia, desde_dia=desde_dia)
#     # crud_op.delete_by_period(table=t_ventas, model=ventas_model, anno = anno, mes = mes)
#     # crud_op.delete_by_period(table=t_clientes, model=clientes_model, desde_dia=desde_dia)
#     crud_op.delete_by_period(table=t_cobranza, model=cobranzas_model, anno = anno, mes = mes, dia = dia, desde_dia=desde_dia)


#     # print(integration.upload_to_db(sheet=co_sheet))