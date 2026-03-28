from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from decimal import Decimal


# ─── CategoriaGasto Schemas ───────────────────────────────────────────────────

class CategoriaGastoCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=50, examples=["Hormiga"])


class CategoriaGastoUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2, max_length=50)


class CategoriaGastoResponse(BaseModel):
    id: int
    nombre: str

    class Config:
        from_attributes = True


# ─── Gasto Schemas ─────────────────────────────────────────────────────────────

class GastoCreate(BaseModel):
    usuario_id: int = Field(..., gt=0, description="ID del usuario")
    categoria_id: int = Field(..., gt=0, description="ID de la categoría de gasto")
    descripcion: str = Field(..., min_length=3, max_length=255, examples=["Café diario"])
    monto: Decimal = Field(..., gt=0, max_digits=15, decimal_places=2, examples=[45.50])
    fecha: date = Field(..., examples=["2026-03-27"])


class GastoUpdate(BaseModel):
    usuario_id: Optional[int] = Field(None, gt=0)
    categoria_id: Optional[int] = Field(None, gt=0)
    descripcion: Optional[str] = Field(None, min_length=3, max_length=255)
    monto: Optional[Decimal] = Field(None, gt=0, max_digits=15, decimal_places=2)
    fecha: Optional[date] = None


class GastoResponse(BaseModel):
    id: int
    usuario_id: int
    categoria_id: int
    descripcion: str
    monto: Decimal
    fecha: date

    class Config:
        from_attributes = True
