import os
import sys
from pathlib import Path
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
import logging


DATABASE_URL = "postgresql+psycopg2://dw_admin:7O=m6*gH8BO1JWtAt1~@10.17.15.44:10232/datahub_center"
if not DATABASE_URL:
    raise ValueError("DATABASE_URL no está definido. Configure variable de entorno.")

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)  # 2. creacion de sesion

def get_db(): # 3. crecion de funcion de sesion maker
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
