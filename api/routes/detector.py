import io

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from PIL import Image

from domain import detector_danos_cnn

router = APIRouter(prefix="/detector")


def _evaluar(datos: bytes) -> dict:
    try:
        imagen = Image.open(io.BytesIO(datos)).convert("RGB").resize((224, 224))
    except Exception:
        raise HTTPException(400, "imagen invalida")
    hay, prob = detector_danos_cnn.hay_dano(imagen)
    return {"hay": bool(hay), "prob": float(prob)}


@router.post("/evaluar")
async def evaluar(request: Request):
    """El robot manda una foto (o un recorte) en PNG o JPG y el backend contesta si hay dano y con que probabilidad, con el mismo modelo,
    temperatura y umbral que usa para las fotos de la inspeccion."""
    return await run_in_threadpool(_evaluar, await request.body())
