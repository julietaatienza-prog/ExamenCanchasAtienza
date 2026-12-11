from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from src.db.models.reserva_model import ESTADO_CONFIRMADA, Reserva


class ReservaRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, reserva_id: int) -> Reserva | None:
        return self.db.query(Reserva).filter(Reserva.id == reserva_id).first()

    def list_all(self, fecha: date | None = None, cancha_id: int | None = None) -> list[Reserva]:
        query = self.db.query(Reserva)
        if fecha is not None:
            query = query.filter(Reserva.fecha == fecha)
        if cancha_id is not None:
            query = query.filter(Reserva.cancha_id == cancha_id)
        return query.order_by(Reserva.fecha.desc(), Reserva.hora_inicio).all()

    # ----------------------------------------------------------------- ENDPOINT 2
    def list_confirmadas(self, cancha_id: int, fecha: date) -> list[Reserva]:
        # TODO: devolver las reservas CONFIRMADAS de esa cancha en esa fecha
        return self.db.query(Reserva).filter_by(
            cancha_id=cancha_id, fecha=fecha, estado=ESTADO_CONFIRMADA
        ).all()

    def create(self, cancha_id: int, cliente_id: int, fecha: date, hora_inicio: int,
               duracion_horas: int, precio_total: Decimal) -> Reserva:
        # TODO: crear la reserva (estado ESTADO_CONFIRMADA), add + commit + refresh y devolverla
        reserva = Reserva(
            cancha_id=cancha_id,
            cliente_id=cliente_id,
            fecha=fecha,
            hora_inicio=hora_inicio,
            duracion_horas=duracion_horas,
            precio_total=precio_total,
            estado=ESTADO_CONFIRMADA,
        )
        self.db.add(reserva)
        self.db.commit()
        self.db.refresh(reserva)
        return reserva

    # ----------------------------------------------------------------- ENDPOINT 3
    def update(self, reserva: Reserva) -> Reserva:
        self.db.commit()
        self.db.refresh(reserva)
        return reserva
