
from sqlalchemy import Column, Integer, String, Numeric, DateTime
from datetime import datetime
from app.models.declarative_base import Base

class OdooBudgetsCSVStaging(Base):
    __tablename__ = 'odoo_budgets_csv_staging'
    __table_args__ = (
        {'schema': 'public'}  
    )
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    concepto = Column(String, nullable=True)
    contacto = Column(String, nullable=True)
    descripcion = Column(String, nullable=True)
    fecha = Column(String, nullable=True)
    gerencias = Column(String, nullable=True)
    importe = Column(Numeric(15, 2), nullable=True)
    importe_dolar = Column(Numeric(15, 2), nullable=True)
    ref = Column(String, nullable=True)
    sub_concepto = Column(String, nullable=True)
    sucursales= Column(String, nullable=True)
    empresa_ciudad = Column(String, nullable=True)