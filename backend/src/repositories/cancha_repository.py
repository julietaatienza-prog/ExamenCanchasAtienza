from decimal import Decimal

from sqlalchemy.orm import Session

from src.db.models.cancha_model import Cancha


class CanchaRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, nombre: str, tipo: str, precio_hora: Decimal, techada: bool) -> Cancha:
        cancha = Cancha(nombre=nombre, tipo=tipo, precio_hora=precio_hora, techada=techada)
        self.db.add(cancha)
        self.db.commit()
        self.db.refresh(cancha)
        return cancha

    def find_by_id(self, cancha_id: int) -> Cancha | None:
        return self.db.query(Cancha).filter(Cancha.id == cancha_id).first()

    def find_by_nombre(self, nombre: str) -> Cancha | None:
        return self.db.query(Cancha).filter(Cancha.nombre == nombre).first()

    def list_all(self) -> list[Cancha]:
        return self.db.query(Cancha).order_by(Cancha.id).all()
