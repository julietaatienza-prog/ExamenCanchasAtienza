from src.db.models.cliente_model import Cliente
from src.dtos.cliente_dto import ClienteResponseDTO


def to_cliente_response(cliente: Cliente) -> ClienteResponseDTO:
    return ClienteResponseDTO.model_validate(cliente)
