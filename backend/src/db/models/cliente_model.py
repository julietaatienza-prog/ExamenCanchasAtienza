from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.sql import func

from src.db.connection import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    telefono = Column(String(30), nullable=False)
    fecha_registro = Column(DateTime, server_default=func.now())
