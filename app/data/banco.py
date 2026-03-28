from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.data.db import Base


class TipoInstitucion(Base):
    __tablename__ = "tipos_institucion"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, unique=True)

    # Relación (sincronizada con Pi_widata: instituciones, no bancos)
    instituciones = relationship("Institucion", back_populates="tipo", cascade="all, delete-orphan")


class Institucion(Base):
    __tablename__ = "instituciones"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False, unique=True)
    tipo_id = Column(Integer, ForeignKey("tipos_institucion.id", ondelete="CASCADE"), nullable=False)

    # Relaciones
    tipo = relationship("TipoInstitucion", back_populates="instituciones")
    creditos = relationship("Credito", back_populates="institucion", cascade="all, delete-orphan")
