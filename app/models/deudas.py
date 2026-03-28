from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal


# ─── Credito Schemas ───────────────────────────────────────────────────────────

class CreditoCreate(BaseModel):
    usuario_id: int = Field(..., gt=0, description="ID del usuario")
    institucion_id: int = Field(..., gt=0, description="ID de la institución")
    limite_credito: Decimal = Field(..., gt=0, max_digits=15, decimal_places=2, examples=[50000.00])
    deuda_actual: Decimal = Field(..., ge=0, max_digits=15, decimal_places=2, examples=[15000.00])
    tasa_anual: Decimal = Field(..., ge=0, max_digits=5, decimal_places=2, examples=[36.50])
    pago_minimo: Decimal = Field(..., ge=0, max_digits=15, decimal_places=2, examples=[750.00])


class CreditoUpdate(BaseModel):
    usuario_id: Optional[int] = Field(None, gt=0)
    institucion_id: Optional[int] = Field(None, gt=0)
    limite_credito: Optional[Decimal] = Field(None, gt=0, max_digits=15, decimal_places=2)
    deuda_actual: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=2)
    tasa_anual: Optional[Decimal] = Field(None, ge=0, max_digits=5, decimal_places=2)
    pago_minimo: Optional[Decimal] = Field(None, ge=0, max_digits=15, decimal_places=2)


class CreditoResponse(BaseModel):
    id: int
    usuario_id: int
    institucion_id: int
    limite_credito: Decimal
    deuda_actual: Decimal
    tasa_anual: Decimal
    pago_minimo: Decimal
    fecha_registro: Optional[datetime]

    class Config:
        from_attributes = True
