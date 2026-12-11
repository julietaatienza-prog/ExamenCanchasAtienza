from datetime import date

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.connection import get_db
from src.dtos.reserva_dto import CreateReservaDTO, ReservaResponseDTO
from src.schemas.reserva_schema import CreateReservaSchema
from src.services.reserva_service import ReservaService

router = APIRouter(prefix="/reservas", tags=["reservas"])


@router.get("/", response_model=list[ReservaResponseDTO])
def list_reservas(fecha: date | None = None, cancha_id: int | None = None, db: Session = Depends(get_db)):
    """Lista las reservas. Se puede filtrar por ?fecha=2026-12-20 y/o ?cancha_id=1"""
    return ReservaService(db).list_all(fecha, cancha_id)


@router.get("/{reserva_id}", response_model=ReservaResponseDTO)
def get_reserva(reserva_id: int, db: Session = Depends(get_db)):
    return ReservaService(db).get_by_id(reserva_id)


@router.post("/", response_model=ReservaResponseDTO, status_code=status.HTTP_201_CREATED)
def create_reserva(payload: CreateReservaSchema, db: Session = Depends(get_db)):
    # ENDPOINT 2 — TODO: pasar el schema a CreateReservaDTO y llamar a ReservaService.create
    dto = CreateReservaDTO(**payload.model_dump())
    return ReservaService(db).create(dto)


@router.patch("/{reserva_id}/cancelar", response_model=ReservaResponseDTO)
def cancelar_reserva(reserva_id: int, db: Session = Depends(get_db)):
    # ENDPOINT 3 — TODO: llamar a ReservaService.cancelar (mirá GET /api/reservas/{id})
    return ReservaService(db).cancelar(reserva_id)
