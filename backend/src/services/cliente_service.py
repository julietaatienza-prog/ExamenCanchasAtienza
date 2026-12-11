from sqlalchemy.orm import Session

from src.dtos.cliente_dto import ClienteResponseDTO, CreateClienteDTO
from src.mappers.cliente_mapper import to_cliente_response
from src.repositories.cliente_repository import ClienteRepository
from src.utils.errors import ConflictError, NotFoundError


class ClienteService:
    def __init__(self, db: Session):
        self.repo = ClienteRepository(db)

    def get_by_id(self, cliente_id: int) -> ClienteResponseDTO:
        cliente = self.repo.find_by_id(cliente_id)
        if cliente is None:
            raise NotFoundError(f"No existe el cliente {cliente_id}")
        return to_cliente_response(cliente)

    def list_all(self) -> list[ClienteResponseDTO]:
        return [to_cliente_response(c) for c in self.repo.list_all()]

    # ----------------------------------------------------------------- ENDPOINT 1 (HU1)
    def create(self, dto: CreateClienteDTO) -> ClienteResponseDTO:
        # TODO:
        #   1. Normalizar el email: sin espacios al principio ni al final y en minúsculas.
        #   2. Si ya existe un cliente con ese email -> ConflictError (409).
        #   3. Crearlo con el repository y devolver el DTO (to_cliente_response).
        email = dto.email.strip().lower()
        if self.repo.find_by_email(email) is not None:
            raise ConflictError(f"Ya existe un cliente con el email {email}")

        cliente = self.repo.create(
            nombre=dto.nombre, 
            email=email,
            telefono=dto.telefono)
        return to_cliente_response(cliente)

    
