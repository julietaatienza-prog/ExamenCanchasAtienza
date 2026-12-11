from sqlalchemy.orm import Session

from src.db.models.cliente_model import Cliente


class ClienteRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, cliente_id: int) -> Cliente | None:
        return self.db.query(Cliente).filter(Cliente.id == cliente_id).first()

    def list_all(self) -> list[Cliente]:
        return self.db.query(Cliente).order_by(Cliente.nombre).all()

    def find_by_email(self, email: str) -> Cliente | None:
        # TODO: devolver el cliente con ese email, o None si no existe
        return self.db.query(Cliente).filter(Cliente.email == email).first()


    def create(self, nombre: str, email: str, telefono: str) -> Cliente:
        # TODO: crear el cliente, add + commit + refresh y devolverlo
        cliente = Cliente(nombre=nombre, email=email, telefono=telefono)
        self.db.add(cliente)
        self.db.commit()
        self.db.refresh(cliente)
        return cliente

  