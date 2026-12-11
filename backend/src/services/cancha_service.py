from decimal import Decimal

from sqlalchemy.orm import Session

from src.dtos.cancha_dto import CanchaResponseDTO, CreateCanchaDTO
from src.mappers.cancha_mapper import to_cancha_response
from src.repositories.cancha_repository import CanchaRepository
from src.utils.errors import ConflictError


class CanchaService:
    def __init__(self, db: Session):
        self.repo = CanchaRepository(db)

    def create(self, dto: CreateCanchaDTO) -> CanchaResponseDTO:
        """Ejemplo completo: valida que el nombre no esté repetido, crea la cancha y devuelve el DTO."""
        nombre = dto.nombre.strip()
        if self.repo.find_by_nombre(nombre) is not None:
            raise ConflictError(f"Ya existe una cancha llamada '{nombre}'")

        cancha = self.repo.create(
            nombre=nombre,
            tipo=dto.tipo,
            precio_hora=Decimal(str(dto.precio_hora)),
            techada=dto.techada,
        )
        return to_cancha_response(cancha)

    def list_all(self) -> list[CanchaResponseDTO]:
        return [to_cancha_response(c) for c in self.repo.list_all()]
