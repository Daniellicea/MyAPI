from sqlalchemy import Column, Integer, Numeric, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from app.data.db import Base


class Credito(Base):
    __tablename__ = "creditos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    institucion_id = Column(Integer, ForeignKey("instituciones.id", ondelete="CASCADE"), nullable=False)
    limite_credito = Column(Numeric(15, 2), nullable=False)
    deuda_actual = Column(Numeric(15, 2), nullable=False)
    tasa_anual = Column(Numeric(5, 2), nullable=False)
    pago_minimo = Column(Numeric(15, 2), nullable=False)
    fecha_registro = Column(TIMESTAMP, server_default=func.now())

    # Relaciones (sincronizadas con Pi_widata)
    usuario = relationship("Usuario", back_populates="creditos")
    institucion = relationship("Institucion", back_populates="creditos")
