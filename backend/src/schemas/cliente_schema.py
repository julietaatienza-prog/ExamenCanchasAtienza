from pydantic import BaseModel, EmailStr, Field  # noqa: F401


# ----------------------------------------------------------------- ENDPOINT 1
class CreateClienteSchema(BaseModel):
    # TODO: lo que manda el cliente en POST /api/clientes/, con sus validaciones (422):
    #   - nombre: texto, entre 2 y 100 caracteres
    nombre: str = Field(min_length=2, max_length=100)
    #   - email: un email válido   (pista: EmailStr)
    email: EmailStr
    #   - telefono: texto, entre 6 y 30 caracteres
    telefono: str = Field(min_length=6, max_length=30)
    #   Mirá schemas/cancha_schema.py
    
