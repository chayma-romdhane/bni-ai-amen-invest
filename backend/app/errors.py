"""Erreur métier au format unique {code, message, details}."""
from typing import Any, Optional

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class ErreurMetier(Exception):
    def __init__(self, status: int, code: str, message: str,
                 details: Optional[dict[str, Any]] = None):
        self.status, self.code, self.message, self.details = status, code, message, details


def installer_gestion_erreurs(app: FastAPI) -> None:
    @app.exception_handler(ErreurMetier)
    async def _handler(_: Request, exc: ErreurMetier) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status,
            content={"code": exc.code, "message": exc.message, "details": exc.details},
        )
