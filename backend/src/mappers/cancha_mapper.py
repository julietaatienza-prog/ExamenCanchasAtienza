from src.db.models.cancha_model import Cancha
from src.dtos.cancha_dto import CanchaResponseDTO


def to_cancha_response(cancha: Cancha) -> CanchaResponseDTO:
    return CanchaResponseDTO.model_validate(cancha)
