"""
Crea la base de datos, las tablas y los datos de ejemplo la primera vez que se levanta el backend.
Las tablas son las mismas que están en tables.sql.
"""
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

from src.config.env import settings
from src.db.connection import Base, SessionLocal, engine
from src.db.models.cancha_model import Cancha
from src.db.models.cliente_model import Cliente
from src.db.models.reserva_model import ESTADO_CANCELADA, ESTADO_CONFIRMADA, Reserva


def _crear_base_si_no_existe():
    url = make_url(settings.DATABASE_URL)
    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as conexion:
            existe = conexion.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :nombre"), {"nombre": url.database}
            ).scalar()
            if not existe:
                conexion.execute(text(f'CREATE DATABASE "{url.database}"'))
                print(f"Base de datos '{url.database}' creada.")
    finally:
        admin.dispose()


def _cargar_datos_de_ejemplo():
    db = SessionLocal()
    try:
        if db.query(Cancha).count() > 0:
            return

        hoy = date.today()
        cancha1 = Cancha(nombre="Cancha 1", tipo="futbol5", precio_hora=Decimal("20000"), techada=True)
        cancha2 = Cancha(nombre="Cancha 2", tipo="futbol5", precio_hora=Decimal("18000"), techada=False)
        cancha3 = Cancha(nombre="Cancha Grande", tipo="futbol7", precio_hora=Decimal("32000"), techada=False)

        juan = Cliente(nombre="Juan Pérez", email="juan.perez@example.com", telefono="11 5555-1001")
        sofia = Cliente(nombre="Sofía Martínez", email="sofia.martinez@example.com", telefono="11 5555-1002")
        tomas = Cliente(nombre="Tomás García", email="tomas.garcia@example.com", telefono="11 5555-1003")

        db.add_all([cancha1, cancha2, cancha3, juan, sofia, tomas])
        db.flush()

        db.add_all([
            # Ya jugada (no se puede cancelar)
            Reserva(cancha_id=cancha1.id, cliente_id=juan.id, fecha=hoy - timedelta(days=3),
                    hora_inicio=20, duracion_horas=1, precio_total=Decimal("25000"),
                    estado=ESTADO_CONFIRMADA),
            # Cancelada con reintegro total
            Reserva(cancha_id=cancha1.id, cliente_id=sofia.id, fecha=hoy - timedelta(days=1),
                    hora_inicio=10, duracion_horas=1, precio_total=Decimal("20000"),
                    estado=ESTADO_CANCELADA, reintegro=Decimal("20000")),
            # Futuras
            Reserva(cancha_id=cancha2.id, cliente_id=sofia.id, fecha=hoy + timedelta(days=2),
                    hora_inicio=19, duracion_horas=2, precio_total=Decimal("45000"),
                    estado=ESTADO_CONFIRMADA),
            Reserva(cancha_id=cancha3.id, cliente_id=tomas.id, fecha=hoy + timedelta(days=5),
                    hora_inicio=17, duracion_horas=2, precio_total=Decimal("72000"),
                    estado=ESTADO_CONFIRMADA),
        ])
        db.commit()
        print("Datos de ejemplo cargados.")
    finally:
        db.close()


def inicializar_base():
    url = make_url(settings.DATABASE_URL)
    try:
        _crear_base_si_no_existe()
        Base.metadata.create_all(engine)
        _cargar_datos_de_ejemplo()
    except DBAPIError as error:  # no conecta, usuario/clave incorrectos, etc.
        print("\n" + "=" * 70)
        print("No se pudo conectar a PostgreSQL.")
        print("Revisá que PostgreSQL esté corriendo y que el usuario y la contraseña")
        print("de DATABASE_URL en backend/.env sean los de tu pgAdmin.")
        print("=" * 70 + "\n")
        raise error
    print(f"Base de datos: {url.database} en {url.host}:{url.port or 5432}")
