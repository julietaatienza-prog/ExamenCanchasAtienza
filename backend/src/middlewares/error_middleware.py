import traceback

from fastapi import Request
from fastapi.responses import JSONResponse

from src.utils.errors import AppError


async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.__class__.__name__, "message": exc.message},
    )


async def not_implemented_handler(request: Request, exc: NotImplementedError):
    return JSONResponse(
        status_code=501,
        content={"error": "NotImplemented", "message": "Este endpoint todavía no está implementado."},
    )


async def errores_inesperados(request: Request, call_next):
    """Cualquier otro error: 500 con un mensaje, y el detalle completo en la consola del backend."""
    try:
        return await call_next(request)
    except Exception:
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"error": "ErrorInterno", "message": "Error inesperado en el servidor. Mirá la consola del backend."},
        )
