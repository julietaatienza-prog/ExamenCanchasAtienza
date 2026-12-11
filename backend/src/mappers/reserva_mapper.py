from src.db.models.reserva_model import Reserva
from src.dtos.reserva_dto import ReservaResponseDTO


def to_reserva_response(reserva: Reserva) -> ReservaResponseDTO:
    return ReservaResponseDTO(
        id=reserva.id,
        cancha_id=reserva.cancha_id,
        cancha=reserva.cancha.nombre,
        cliente_id=reserva.cliente_id,
        cliente=reserva.cliente.nombre,
        fecha=reserva.fecha,
        hora_inicio=reserva.hora_inicio,
        duracion_horas=reserva.duracion_horas,
        precio_total=reserva.precio_total,
        estado=reserva.estado,
        # ENDPOINT 3 — TODO: reintegro (está en reserva.reintegro)
        reintegro=reserva.reintegro,
        creada_en=reserva.creada_en,
    )
