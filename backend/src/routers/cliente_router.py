from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.connection import get_db
from src.dtos.cliente_dto import ClienteResponseDTO, CreateClienteDTO
from src.schemas.cliente_schema import CreateClienteSchema
from src.services.cliente_service import ClienteService

router = APIRouter(prefix="/clientes", tags=["clientes"])


@router.get("/", response_model=list[ClienteResponseDTO])
def list_clientes(db: Session = Depends(get_db)):
    return ClienteService(db).list_all()


@router.get("/{cliente_id}", response_model=ClienteResponseDTO)
def get_cliente(cliente_id: int, db: Session = Depends(get_db)):
    return ClienteService(db).get_by_id(cliente_id)


@router.post("/", response_model=ClienteResponseDTO, status_code=status.HTTP_201_CREATED)
def create_cliente(payload: CreateClienteSchema, db: Session = Depends(get_db)):
    # ENDPOINT 1 — TODO: pasar el schema a CreateClienteDTO y llamar al service.
    dto = CreateClienteDTO(**payload.model_dump())
    return ClienteService(db).create(dto)
    #   Mirá cómo está hecho POST /api/canchas/ en cancha_router.py
    

