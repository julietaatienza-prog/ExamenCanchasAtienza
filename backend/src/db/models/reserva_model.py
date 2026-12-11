from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.db.connection import Base

ESTADO_CONFIRMADA = "confirmada"
ESTADO_CANCELADA = "cancelada"


class Reserva(Base):
    __tablename__ = "reservas"

    id = Column(Integer, primary_key=True)
    cancha_id = Column(Integer, ForeignKey("canchas.id"), nullable=False)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    fecha = Column(Date, nullable=False)
    hora_inicio = Column(Integer, nullable=False)     # 9 a 23 (hora en punto)
    duracion_horas = Column(Integer, nullable=False)  # 1 o 2
    precio_total = Column(Numeric(10, 2), nullable=False)
    estado = Column(String(20), nullable=False, default=ESTADO_CONFIRMADA)
    reintegro = Column(Numeric(10, 2), nullable=True)  # solo si se canceló
    creada_en = Column(DateTime, server_default=func.now())

    cancha = relationship("Cancha")
    cliente = relationship("Cliente")
