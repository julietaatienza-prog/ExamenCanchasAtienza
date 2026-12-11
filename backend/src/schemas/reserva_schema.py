from datetime import date  # noqa: F401

from pydantic import BaseModel, Field  # noqa: F401


# ----------------------------------------------------------------- ENDPOINT 2
class CreateReservaSchema(BaseModel):
    # TODO: lo que manda el cliente en POST /api/reservas/, con sus validaciones (422):
    #   - cancha_id y cliente_id: enteros
    #   - fecha: una fecha   (pista: date)
    #   - hora_inicio: entero de 9 a 23
    #   - duracion_horas: entero, 1 o 2
    cancha_id: int
    cliente_id: int
    fecha: date
    hora_inicio: int = Field(ge=9, le=23)
    duracion_horas: int = Field(ge=1, le=2)
