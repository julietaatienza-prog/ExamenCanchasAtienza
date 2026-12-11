from pydantic import BaseModel


class CreateCanchaDTO(BaseModel):
    nombre: str
    tipo: str
    precio_hora: float
    techada: bool


class CanchaResponseDTO(BaseModel):
    id: int
    nombre: str
    tipo: str
    precio_hora: float
    techada: bool

    model_config = {"from_attributes": True}
