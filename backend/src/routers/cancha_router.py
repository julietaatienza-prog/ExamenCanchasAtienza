from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.connection import get_db
from src.dtos.cancha_dto import CanchaResponseDTO, CreateCanchaDTO
from src.schemas.cancha_schema import CreateCanchaSchema
from src.services.cancha_service import CanchaService

router = APIRouter(prefix="/canchas", tags=["canchas"])


@router.post("/", response_model=CanchaResponseDTO, status_code=status.HTTP_201_CREATED)
def create_cancha(payload: CreateCanchaSchema, db: Session = Depends(get_db)):
    """Ejemplo completo: valida con Schema, arma DTO, llama al service."""
    dto = CreateCanchaDTO(**payload.model_dump())
    return CanchaService(db).create(dto)


@router.get("/", response_model=list[CanchaResponseDTO])
def list_canchas(db: Session = Depends(get_db)):
    return CanchaService(db).list_all()
