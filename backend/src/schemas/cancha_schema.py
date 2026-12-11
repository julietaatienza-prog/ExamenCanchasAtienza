from typing import Literal

from pydantic import BaseModel, Field


class CreateCanchaSchema(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    tipo: Literal["futbol5", "futbol7"]
    precio_hora: float = Field(gt=0)
    techada: bool = False
