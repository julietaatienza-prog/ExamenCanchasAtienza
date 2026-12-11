from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.db.init_db import inicializar_base
from src.middlewares.error_middleware import app_error_handler, errores_inesperados, not_implemented_handler
from src.routers import cancha_router, cliente_router, reserva_router
from src.utils.errors import AppError


@asynccontextmanager
async def lifespan(app: FastAPI):
    inicializar_base()
    yield


app = FastAPI(title="Examen - Reservas de canchas", lifespan=lifespan)

app.add_exception_handler(AppError, app_error_handler)
app.add_exception_handler(NotImplementedError, not_implemented_handler)
app.middleware("http")(errores_inesperados)

# El frontend corre en otro puerto (3000), por eso hay que habilitar CORS.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cancha_router.router, prefix="/api")
app.include_router(cliente_router.router, prefix="/api")
app.include_router(reserva_router.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
