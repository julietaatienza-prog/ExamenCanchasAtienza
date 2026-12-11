from datetime import date, datetime

from pydantic import BaseModel


# ----------------------------------------------------------------- ENDPOINT 2
class CreateReservaDTO(BaseModel):
    # TODO: los datos que el router le pasa al service para crear una reserva
    cancha_id: int
    cliente_id: int
    fecha: date
    hora_inicio: int
    duracion_horas: int


class ReservaResponseDTO(BaseModel):
    id: int
    cancha_id: int
    cancha: str          # nombre de la cancha
    cliente_id: int
    cliente: str         # nombre del cliente
    fecha: date
    hora_inicio: int
    duracion_horas: int
    precio_total: float
    estado: str
    # ENDPOINT 3 — TODO: agregar "reintegro": lo que se le devuelve al cancelar (número, o None si no se canceló)
    reintegro: float | None = None
    creada_en: datetime
