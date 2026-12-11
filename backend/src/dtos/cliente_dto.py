from datetime import datetime

from pydantic import BaseModel


# ----------------------------------------------------------------- ENDPOINT 1
class CreateClienteDTO(BaseModel):
    # TODO: los datos que el router le pasa al service para crear un cliente
    nombre: str
    email: str
    telefono: str


class ClienteResponseDTO(BaseModel):
    id: int
    nombre: str
    email: str
    telefono: str
    fecha_registro: datetime

    model_config = {"from_attributes": True}
