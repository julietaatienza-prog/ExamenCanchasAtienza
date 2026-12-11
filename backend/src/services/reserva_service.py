from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from src.db.models.reserva_model import ESTADO_CANCELADA
from src.dtos.reserva_dto import CreateReservaDTO, ReservaResponseDTO
from src.mappers.reserva_mapper import to_reserva_response
from src.repositories.cancha_repository import CanchaRepository
from src.repositories.cliente_repository import ClienteRepository
from src.repositories.reserva_repository import ReservaRepository
from src.utils.errors import BadRequestError, ConflictError, NotFoundError

HORA_CIERRE = 24
HORA_PICO = 18
RECARGO_HORA_PICO = Decimal("1.25")
HORAS_PARA_REINTEGRO_TOTAL = 24


class ReservaService:
    def __init__(self, db: Session):
        self.repo = ReservaRepository(db)
        self.cancha_repo = CanchaRepository(db)
        self.cliente_repo = ClienteRepository(db)

    def get_by_id(self, reserva_id: int) -> ReservaResponseDTO:
        reserva = self.repo.find_by_id(reserva_id)
        if reserva is None:
            raise NotFoundError(f"No existe la reserva {reserva_id}")
        return to_reserva_response(reserva)

    def list_all(self, fecha: date | None = None, cancha_id: int | None = None) -> list[ReservaResponseDTO]:
        return [to_reserva_response(r) for r in self.repo.list_all(fecha, cancha_id)]

    # ----------------------------------------------------------------- ENDPOINT 2 (HU2)
    def create(self, dto: CreateReservaDTO) -> ReservaResponseDTO:
        # TODO:
        #   1. La fecha no puede ser anterior a hoy                           -> BadRequestError (400)
        #   2. El turno no puede terminar después de HORA_CIERRE              -> BadRequestError (400)
        #   3. El cliente tiene que existir                                   -> NotFoundError (404)
        #      y la cancha también                                            -> NotFoundError (404)
        #   4. No se puede superponer con otra reserva CONFIRMADA de esa cancha ese día -> ConflictError (409)
        #      (uno que termina a las 20 y otro que empieza a las 20 NO se superponen)
        #   5. Calcular el precio hora por hora: cada hora cuesta precio_hora,
        #      y las que arrancan desde HORA_PICO cuestan precio_hora * RECARGO_HORA_PICO
        #   6. Crear la reserva (estado confirmada) con el repository y devolver el DTO.
        #   Ojo: los precios son Decimal.
        if dto.fecha < date.today():
            raise BadRequestError("La fecha de la reserva no puede ser anterior a hoy")

        hora_fin = dto.hora_inicio + dto.duracion_horas
        if hora_fin > HORA_CIERRE:
            raise BadRequestError("La reserva no puede terminar después del cierre")

        if self.cliente_repo.find_by_id(dto.cliente_id) is None:
            raise NotFoundError(f"No existe el cliente {dto.cliente_id}")
        cancha = self.cancha_repo.find_by_id(dto.cancha_id)
        if cancha is None:
            raise NotFoundError(f"No existe la cancha {dto.cancha_id}")

        for reserva in self.repo.list_confirmadas(dto.cancha_id, dto.fecha):
            fin_reserva = reserva.hora_inicio + reserva.duracion_horas
            if dto.hora_inicio < fin_reserva and reserva.hora_inicio < hora_fin:
                raise ConflictError("El turno se superpone con una reserva confirmada")

        precio_total = sum((cancha.precio_hora * RECARGO_HORA_PICO if hora >= HORA_PICO else cancha.precio_hora for hora in range(dto.hora_inicio, hora_fin)), Decimal("0"))

        reserva = self.repo.create(
            cancha_id=dto.cancha_id,
            cliente_id=dto.cliente_id,
            fecha=dto.fecha,
            hora_inicio=dto.hora_inicio,
            duracion_horas=dto.duracion_horas,
            precio_total=precio_total,
        )
        return to_reserva_response(reserva)

    # ----------------------------------------------------------------- ENDPOINT 3 (HU3)
    def cancelar(self, reserva_id: int) -> ReservaResponseDTO:
        # TODO:
        #   1. La reserva tiene que existir                                   -> NotFoundError (404)
        #   2. Si ya estaba cancelada                                         -> ConflictError (409)
        #   3. Si el turno ya empezó o ya se jugó                             -> BadRequestError (400)
        #      Pista: datetime.combine(reserva.fecha, datetime.min.time()) + timedelta(hours=reserva.hora_inicio)
        #   4. Reintegro: el 100% del precio_total si faltan HORAS_PARA_REINTEGRO_TOTAL o más; si no, el 50%.
        #   5. Pasar la reserva a cancelada, guardarla con el repository y devolver el DTO.
        reserva = self.repo.find_by_id(reserva_id)
        if reserva is None:
            raise NotFoundError(f"No existe la reserva {reserva_id}")
        if reserva.estado == ESTADO_CANCELADA:
            raise ConflictError("La reserva ya está cancelada")

        inicio = datetime.combine(reserva.fecha, datetime.min.time()) + timedelta(hours=reserva.hora_inicio)
        tiempo_restante = inicio - datetime.now()
        if tiempo_restante <= timedelta(0):
            raise BadRequestError("El turno ya empezó")

        reserva.reintegro = reserva.precio_total
        if tiempo_restante < timedelta(hours=HORAS_PARA_REINTEGRO_TOTAL):
            reserva.reintegro = (reserva.precio_total * Decimal("0.5")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        reserva.estado = ESTADO_CANCELADA
        return to_reserva_response(self.repo.update(reserva))
