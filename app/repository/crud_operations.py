from pandas.core import base
from app.database.connection import get_db
from app.models.dispatch_lines_csv_stagin import DispatchLinesCSVStaging
from app.models.odoo_budgets_csv_staging import OdooBudgetsCSVStaging
from typing import List, Dict, Any, Type
from app.models.declarative_base import Base
from sqlalchemy import and_, true, func
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
import logging


class ExcelCrudOperations:

    def delete_by_period(self, table: str, model: Type[Base], anno: int | None = None, mes: str | None = None, dia: str | None = None, desde_dia: bool = False):

        
        db = next(get_db())
        try:
            filters = []
            if table == "dispatch_lines_csv_staging":
                
                if anno is not None and mes is not None and dia is not None:
                    # Normalizar tipos provenientes de la UI (Dropdowns devuelven str)
                    try:
                        anno_int = int(anno)
                    except Exception:
                        raise ValueError(f"El año debe ser numérico. Valor recibido: {anno}")

                    # Mapear nombre de mes en español a número si aplica
                    month_map = {
                        "ENERO": 1, "FEBRERO": 2, "MARZO": 3, "ABRIL": 4, "MAYO": 5, "JUNIO": 6,
                        "JULIO": 7, "AGOSTO": 8, "SEPTIEMBRE": 9, "OCTUBRE": 10, "NOVIEMBRE": 11, "DICIEMBRE": 12
                    }
                    if isinstance(mes, str):
                        mes_upper = mes.strip().upper()
                        if mes_upper in month_map:
                            mes_int = month_map[mes_upper]
                        else:
                            try:
                                mes_int = int(mes)
                            except Exception:
                                raise ValueError(f"El mes debe ser numérico o un nombre válido. Valor recibido: {mes}")
                    else:
                        mes_int = int(mes)

                    try:
                        dia_int = int(dia)
                    except Exception:
                        raise ValueError(f"El día debe ser numérico. Valor recibido: {dia}")

                    # Construir la fecha en formato 'YYYY-MM-DD'
                    fecha_str = f"{anno_int:04d}-{mes_int:02d}-{dia_int:02d}"
                    if desde_dia:
                        # Eliminar desde la fecha especificada en adelante (inclusive)
                        filters.append(model.fecha_documento >= fecha_str)
                    else:
                        # Eliminar solo registros con esa fecha exacta
                        filters.append(model.fecha_documento == fecha_str)
                else:
                    raise ValueError("Para 'dispatch_lines_csv_staging' se requieren anno, mes y dia.")
                
            elif table == "odoo_budgets_csv_staging":
                if anno is not None and mes is not None and dia is not None:
                    try:
                        anno_int = int(anno)
                    except Exception:
                        raise ValueError(f"El año debe ser numérico. Valor recibido: {anno}")

                    # Mapear nombre de mes en español a número si aplica
                    month_map = {
                        "ENERO": 1, "FEBRERO": 2, "MARZO": 3, "ABRIL": 4, "MAYO": 5, "JUNIO": 6,
                        "JULIO": 7, "AGOSTO": 8, "SEPTIEMBRE": 9, "OCTUBRE": 10, "NOVIEMBRE": 11, "DICIEMBRE": 12
                    }
                    if isinstance(mes, str):
                        mes_upper = mes.strip().upper()
                        if mes_upper in month_map:
                            mes_int = month_map[mes_upper]
                        else:
                            try:
                                mes_int = int(mes)
                            except Exception:
                                raise ValueError(f"El mes debe ser numérico o un nombre válido. Valor recibido: {mes}")
                    else:
                        mes_int = int(mes)

                    try:
                        dia_int = int(dia)
                    except Exception:
                        raise ValueError(f"El día debe ser numérico. Valor recibido: {dia}")
                    # Construir la fecha en formato 'YYYY-MM-DD'
                    fecha_str = f"{anno_int:04d}-{mes_int:02d}-{dia_int:02d}"
                    
                    
                    print(f"{fecha_str}")
                    if desde_dia:
                        # Eliminar desde la fecha especificada en adelante (inclusive)
                        filters.append(model.fecha >= fecha_str)
                        print(f"{model.fecha}")
                    else:
                        # Eliminar solo registros con esa fecha exacta
                        filters.append(model.fecha == fecha_str)
                else:
                    raise ValueError("Para 'odoo budgets csv' se requieren anno, mes y dia.")



            delete_count = db.query(model).filter(and_(*filters)).delete(synchronize_session=False)
            db.commit()
            return delete_count
        except Exception as e:
            db.rollback()
            logging.error(f"Error al eliminar registros por periodo: {e}")
            raise
        finally:
            db.close()
            
    def validate_data(self, records: list[dict], table:str) -> dict[str, list[dict]] | None:

        if not records:
           return {
            'errors': ['Critial error, not file founded'],
            'warnings':[ 'The process wont continue']
            }

        errors = []
        warnings = []

        if errors or warnings:
            return {
                'errors': errors,
                'warnings': warnings
            }
        else:
            return {
                'errors': [],
                'warnings': []
            }

    def bulk_create(self, records: list, model_class):

        if not records:
            logging.warning("No se proporcionaron registros para crear")
            return []

        try:
            db = next(get_db())
            db_objects = []
            for record in records:
                try:
                    db_obj = model_class(**record)
                    db_objects.append(db_obj)
                except Exception as e:
                    logging.error(f"Error al procesar registro: {record}. Error: {str(e)}")
                    continue

            if not db_objects:
                logging.warning("No se pudo crear ningún objeto válido")
                return []

            db.bulk_save_objects(db_objects)
            db.commit()
            
            logging.info(f"Se crearon {len(db_objects)} registros exitosamente para el modelo {model_class.__name__}")
            return db_objects

        except IntegrityError as e:
            error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
            if "duplicate key value violates unique constraint" in error_msg:
                error_info = self._parse_error_constraint_unico(error_msg)
                logging.error(f"Error de constraint único: {error_info['formatted_message']}")
                raise IntegrityError(
                    statement=e.statement,
                    params=e.params,
                    orig=Exception(error_info['formatted_message'])
                )
            else:
                logging.error(f"Error de integridad en base de datos: {str(e)}")
                raise

        except SQLAlchemyError as e:
            logging.error(f"Error al crear registros en lote: {str(e)}")
            raise
        except Exception as e:
            logging.error(f"Error inesperado al crear registros: {str(e)}")
            raise

    def _parse_error_constraint_unico(self, error_msg: str) -> dict:

        try:
            # Extraer el nombre de la constraint del mensaje de error
            if "duplicate key value violates unique constraint" in error_msg:
                # Buscar el nombre de la constraint entre comillas
                import re
                constraint_match = re.search(r'constraint "([^"]+)"', error_msg)
                constraint_name = constraint_match.group(1) if constraint_match else "constraint desconocida"
                
                return {
                    'constraint_name': constraint_name,
                    'formatted_message': f"Error de duplicado: Ya existe un registro con los mismos valores únicos (constraint: {constraint_name})"
                }
            else:
                return {
                    'constraint_name': 'unknown',
                    'formatted_message': f"Error de integridad: {error_msg}"
                }
        except Exception as e:
            logging.error(f"Error al parsear mensaje de constraint: {e}")
            return {
                'constraint_name': 'unknown',
                'formatted_message': f"Error de integridad: {error_msg}"
            }
