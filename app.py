"""REST API сервиса резервирования."""

import json
import os
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StrictInt

from inventory import BusinessError, Shop

DEFAULT_CONFIG = Path(__file__).parent / "examples" / "config.json"

ERROR_STATUSES = {
    "duplicate_id": 409,
    "unknown_sku": 404,
    "invalid_quantity": 422,
    "insufficient_stock": 409,
    "not_active": 404,
}


class ReservationRequest(BaseModel):
    id: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]+$")]
    sku: str
    quantity: StrictInt


def create_app(config_path: str | Path | None = None) -> FastAPI:
    """Создаёт приложение с новым состоянием из файла начальных данных."""
    path = config_path or os.getenv("APP_CONFIG") or DEFAULT_CONFIG
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    shop = Shop(config["stock"])

    api = FastAPI(title="Последняя коробка")

    @api.exception_handler(BusinessError)
    async def business_error(request: Request, error: BusinessError) -> JSONResponse:
        return JSONResponse(
            status_code=ERROR_STATUSES[error.code],
            content={"detail": error.code},
        )

    @api.post("/reservations", status_code=201)
    async def create_reservation(body: ReservationRequest) -> dict:
        shop.reserve(body.id, body.sku, body.quantity)
        return {"id": body.id}

    @api.delete("/reservations/{reservation_id}", status_code=204)
    async def cancel_reservation(reservation_id: str) -> Response:
        shop.cancel(reservation_id)
        return Response(status_code=204)

    @api.get("/state")
    async def get_state() -> dict:
        return shop.state()

    return api


app = create_app()
