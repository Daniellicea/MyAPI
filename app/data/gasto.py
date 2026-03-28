from sqlalchemy import Column, Integer, String, Numeric, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.data.db import Base


class CategoriaGasto(Base):
    __tablename__ = "categorias_gasto"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), nullable=False, unique=True)

    # Relación
    gastos = relationship("Gasto", back_populates="categoria", cascade="all, delete-orphan")


class Gasto(Base):
    __tablename__ = "gastos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    categoria_id = Column(Integer, ForeignKey("categorias_gasto.id", ondelete="CASCADE"), nullable=False)
    descripcion = Column(String(255), nullable=False)
    monto = Column(Numeric(15, 2), nullable=False)
    fecha = Column(Date, nullable=False)

    # Relaciones
    usuario = relationship("Usuario", back_populates="gastos")
    categoria = relationship("CategoriaGasto", back_populates="gastos")
