from sqlalchemy import Boolean, Column, Integer, Numeric, String

from src.db.connection import Base


class Cancha(Base):
    __tablename__ = "canchas"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), unique=True, nullable=False)
    tipo = Column(String(20), nullable=False)  # 'futbol5' o 'futbol7'
    precio_hora = Column(Numeric(10, 2), nullable=False)
    techada = Column(Boolean, nullable=False, default=False)
