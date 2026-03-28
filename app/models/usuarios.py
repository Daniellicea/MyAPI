from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ─── Usuario Schemas ───────────────────────────────────────────────────────────

class UsuarioCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100, examples=["Juan"])
    apellidos: str = Field(..., min_length=2, max_length=100, examples=["Pérez López"])
    edad: int = Field(..., gt=0, le=125, description="Edad válida entre 1 y 125")
    telefono: Optional[str] = Field(None, max_length=20, examples=["5551234567"])
    email: str = Field(..., min_length=5, max_length=150, examples=["juan@correo.com"])
    password_hash: str = Field(..., min_length=6, max_length=255, examples=["hashed_password_123"])


class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2, max_length=100)
    apellidos: Optional[str] = Field(None, min_length=2, max_length=100)
    edad: Optional[int] = Field(None, gt=0, le=125)
    telefono: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, min_length=5, max_length=150)
    password_hash: Optional[str] = Field(None, min_length=6, max_length=255)


class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    apellidos: str
    edad: int
    telefono: Optional[str]
    email: str
    fecha_registro: Optional[datetime]

    class Config:
        from_attributes = True
