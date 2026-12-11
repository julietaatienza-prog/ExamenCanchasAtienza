from pathlib import Path
import re

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Carpeta backend/ (este archivo está en backend/src/config/env.py)
BACKEND = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    DATABASE_URL: str
    PORT: int = 8000

    # Se leen en orden y el último que exista gana:
    #   .env.example (valores por defecto) -> .env.txt (por si el Bloc de notas le agregó .txt) -> .env
    # Siempre desde la carpeta backend/, se ejecute desde donde se ejecute.
    # utf-8-sig: tolera la marca BOM que agrega el Bloc de notas.
    model_config = SettingsConfigDict(
        env_file=(BACKEND / ".env.example", BACKEND / ".env.txt", BACKEND / ".env"),
        env_file_encoding="utf-8-sig",
        extra="ignore",
    )

    @field_validator("DATABASE_URL")
    @classmethod
    def usar_pg8000(cls, url: str) -> str:
        """Usa el driver pg8000 (Python puro: anda en cualquier Windows, de 32 o 64 bits o ARM).
        Acepta postgresql://, postgres:// o postgresql+psycopg2:// y los pasa a postgresql+pg8000://"""
        return re.sub(r"^postgres(ql)?(\+\w+)?://", "postgresql+pg8000://", url.strip())


settings = Settings()
