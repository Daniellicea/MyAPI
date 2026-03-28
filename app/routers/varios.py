import asyncio
from fastapi import APIRouter

routerV = APIRouter(
    prefix="/inicio",
    tags=["Inicio"]
)


@routerV.get("/")
async def bienvenido():
    return {"mensaje": "Bienvenido a FastAPI - Widata API"}


@routerV.get("/holamundo")
async def hola():
    await asyncio.sleep(2)
    return {
        "mensaje": "Hola mundo",
        "status": "200"
    }


@routerV.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Widata API"}
