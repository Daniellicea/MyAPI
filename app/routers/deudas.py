from fastapi import status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session

from app.data.db import get_db
from app.data.deuda import Credito as CreditoDB
from app.data.usuario import Usuario as UsuarioDB
from app.data.banco import Institucion as InstitucionDB
from app.models.deudas import CreditoCreate, CreditoUpdate
from app.security.auth import verificar_peticion

router = APIRouter(
    prefix="/v1/creditos",
    tags=["Créditos"]
)


# ─── GET: Obtener todos los créditos ──────────────────────────────────────────

@router.get("/")
async def leer_creditos(db: Session = Depends(get_db)):
    creditos = db.query(CreditoDB).all()
    return {
        "status": "200",
        "total": len(creditos),
        "creditos": [
            {
                "id": c.id,
                "usuario_id": c.usuario_id,
                "institucion_id": c.institucion_id,
                "limite_credito": float(c.limite_credito),
                "deuda_actual": float(c.deuda_actual),
                "tasa_anual": float(c.tasa_anual),
                "pago_minimo": float(c.pago_minimo),
                "fecha_registro": str(c.fecha_registro) if c.fecha_registro else None
            }
            for c in creditos
        ]
    }


# ─── GET: Obtener crédito por ID ──────────────────────────────────────────────

@router.get("/{id}")
async def consulta_credito(id: int, db: Session = Depends(get_db)):
    credito = db.query(CreditoDB).filter(CreditoDB.id == id).first()
    if not credito:
        raise HTTPException(status_code=404, detail="Crédito no encontrado")
    return {
        "status": "200",
        "credito": {
            "id": credito.id,
            "usuario_id": credito.usuario_id,
            "institucion_id": credito.institucion_id,
            "limite_credito": float(credito.limite_credito),
            "deuda_actual": float(credito.deuda_actual),
            "tasa_anual": float(credito.tasa_anual),
            "pago_minimo": float(credito.pago_minimo),
            "fecha_registro": str(credito.fecha_registro) if credito.fecha_registro else None
        }
    }


# ─── GET: Créditos por usuario ────────────────────────────────────────────────

@router.get("/usuario/{usuario_id}")
async def creditos_por_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    creditos = db.query(CreditoDB).filter(CreditoDB.usuario_id == usuario_id).all()
    return {
        "status": "200",
        "usuario": usuario.nombre,
        "total": len(creditos),
        "creditos": [
            {
                "id": c.id,
                "institucion_id": c.institucion_id,
                "limite_credito": float(c.limite_credito),
                "deuda_actual": float(c.deuda_actual),
                "tasa_anual": float(c.tasa_anual),
                "pago_minimo": float(c.pago_minimo)
            }
            for c in creditos
        ]
    }


# ─── POST: Crear crédito ──────────────────────────────────────────────────────

@router.post("/", status_code=status.HTTP_201_CREATED)
async def crear_credito(datos: CreditoCreate, db: Session = Depends(get_db)):
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id == datos.usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    institucion = db.query(InstitucionDB).filter(InstitucionDB.id == datos.institucion_id).first()
    if not institucion:
        raise HTTPException(status_code=404, detail="Institución no encontrada")

    nuevo = CreditoDB(
        usuario_id=datos.usuario_id,
        institucion_id=datos.institucion_id,
        limite_credito=datos.limite_credito,
        deuda_actual=datos.deuda_actual,
        tasa_anual=datos.tasa_anual,
        pago_minimo=datos.pago_minimo
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return {
        "mensaje": "Crédito creado exitosamente",
        "credito": {
            "id": nuevo.id,
            "usuario_id": nuevo.usuario_id,
            "institucion_id": nuevo.institucion_id,
            "limite_credito": float(nuevo.limite_credito),
            "deuda_actual": float(nuevo.deuda_actual)
        }
    }


# ─── PUT: Actualizar crédito completo ─────────────────────────────────────────

@router.put("/{id}")
async def actualizar_credito(id: int, datos: CreditoCreate, db: Session = Depends(get_db)):
    credito = db.query(CreditoDB).filter(CreditoDB.id == id).first()
    if not credito:
        raise HTTPException(status_code=404, detail="Crédito no encontrado")

    credito.usuario_id = datos.usuario_id
    credito.institucion_id = datos.institucion_id
    credito.limite_credito = datos.limite_credito
    credito.deuda_actual = datos.deuda_actual
    credito.tasa_anual = datos.tasa_anual
    credito.pago_minimo = datos.pago_minimo

    db.commit()
    db.refresh(credito)

    return {
        "mensaje": "Crédito actualizado",
        "credito": {
            "id": credito.id,
            "usuario_id": credito.usuario_id,
            "institucion_id": credito.institucion_id,
            "limite_credito": float(credito.limite_credito),
            "deuda_actual": float(credito.deuda_actual)
        }
    }


# ─── PATCH: Actualizar crédito parcial ────────────────────────────────────────

@router.patch("/{id}")
async def actualizar_credito_parcial(id: int, datos: CreditoUpdate, db: Session = Depends(get_db)):
    credito = db.query(CreditoDB).filter(CreditoDB.id == id).first()
    if not credito:
        raise HTTPException(status_code=404, detail="Crédito no encontrado")

    campos = datos.model_dump(exclude_unset=True)
    for campo, valor in campos.items():
        setattr(credito, campo, valor)

    db.commit()
    db.refresh(credito)

    return {
        "mensaje": "Crédito actualizado parcialmente",
        "credito": {
            "id": credito.id,
            "usuario_id": credito.usuario_id,
            "institucion_id": credito.institucion_id,
            "limite_credito": float(credito.limite_credito),
            "deuda_actual": float(credito.deuda_actual)
        }
    }


# ─── DELETE: Eliminar crédito (requiere autenticación) ────────────────────────

@router.delete("/{id}")
async def eliminar_credito(
    id: int,
    usuarioAuth: str = Depends(verificar_peticion),
    db: Session = Depends(get_db)
):
    credito = db.query(CreditoDB).filter(CreditoDB.id == id).first()
    if not credito:
        raise HTTPException(status_code=404, detail="Crédito no encontrado")

    db.delete(credito)
    db.commit()

    return {
        "mensaje": f"Crédito ID:{id} eliminado por {usuarioAuth}",
        "status": "200"
    }
