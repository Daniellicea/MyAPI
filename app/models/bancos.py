from pydantic import BaseModel, Field
from typing import Optional


# ─── TipoInstitucion Schemas ──────────────────────────────────────────────────

class TipoInstitucionCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100, examples=["Banco Múltiple"])


class TipoInstitucionUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2, max_length=100)


class TipoInstitucionResponse(BaseModel):
    id: int
    nombre: str

    class Config:
        from_attributes = True


# ─── Institucion Schemas ──────────────────────────────────────────────────────

class InstitucionCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=150, examples=["BBVA Bancomer"])
    tipo_id: int = Field(..., gt=0, description="ID del tipo de institución")


class InstitucionUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2, max_length=150)
    tipo_id: Optional[int] = Field(None, gt=0)


class InstitucionResponse(BaseModel):
    id: int
    nombre: str
    tipo_id: int

    class Config:
        from_attributes = True
