from fastapi import status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session

from app.data.db import get_db
from app.data.gasto import Gasto as GastoDB, CategoriaGasto as CategoriaDB
from app.data.usuario import Usuario as UsuarioDB
from app.models.gastos import (
    GastoCreate, GastoUpdate,
    CategoriaGastoCreate, CategoriaGastoUpdate
)
from app.security.auth import verificar_peticion

router = APIRouter(
    prefix="/v1/gastos",
    tags=["Gastos"]
)


# ═══════════════════════════════════════════════════════════════════════════════
# CATEGORÍAS DE GASTO
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/categorias")
async def leer_categorias(db: Session = Depends(get_db)):
    categorias = db.query(CategoriaDB).all()
    return {
        "status": "200",
        "total": len(categorias),
        "categorias": [{"id": c.id, "nombre": c.nombre} for c in categorias]
    }


@router.get("/categorias/{id}")
async def consulta_categoria(id: int, db: Session = Depends(get_db)):
    categoria = db.query(CategoriaDB).filter(CategoriaDB.id == id).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return {"status": "200", "categoria": {"id": categoria.id, "nombre": categoria.nombre}}


@router.post("/categorias", status_code=status.HTTP_201_CREATED)
async def crear_categoria(datos: CategoriaGastoCreate, db: Session = Depends(get_db)):
    existente = db.query(CategoriaDB).filter(CategoriaDB.nombre == datos.nombre).first()
    if existente:
        raise HTTPException(status_code=400, detail="La categoría ya existe")

    nueva = CategoriaDB(nombre=datos.nombre)
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return {"mensaje": "Categoría creada", "categoria": {"id": nueva.id, "nombre": nueva.nombre}}


@router.put("/categorias/{id}")
async def actualizar_categoria(id: int, datos: CategoriaGastoCreate, db: Session = Depends(get_db)):
    categoria = db.query(CategoriaDB).filter(CategoriaDB.id == id).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    categoria.nombre = datos.nombre
    db.commit()
    db.refresh(categoria)
    return {"mensaje": "Categoría actualizada", "categoria": {"id": categoria.id, "nombre": categoria.nombre}}


@router.patch("/categorias/{id}")
async def actualizar_categoria_parcial(id: int, datos: CategoriaGastoUpdate, db: Session = Depends(get_db)):
    categoria = db.query(CategoriaDB).filter(CategoriaDB.id == id).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    campos = datos.model_dump(exclude_unset=True)
    for campo, valor in campos.items():
        setattr(categoria, campo, valor)
    db.commit()
    db.refresh(categoria)
    return {"mensaje": "Categoría actualizada parcialmente", "categoria": {"id": categoria.id, "nombre": categoria.nombre}}


@router.delete("/categorias/{id}")
async def eliminar_categoria(
    id: int,
    usuarioAuth: str = Depends(verificar_peticion),
    db: Session = Depends(get_db)
):
    categoria = db.query(CategoriaDB).filter(CategoriaDB.id == id).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    db.delete(categoria)
    db.commit()
    return {"mensaje": f"Categoría '{categoria.nombre}' eliminada por {usuarioAuth}", "status": "200"}


# ═══════════════════════════════════════════════════════════════════════════════
# GASTOS
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/")
async def leer_gastos(db: Session = Depends(get_db)):
    gastos = db.query(GastoDB).all()
    return {
        "status": "200",
        "total": len(gastos),
        "gastos": [
            {
                "id": g.id,
                "usuario_id": g.usuario_id,
                "categoria_id": g.categoria_id,
                "descripcion": g.descripcion,
                "monto": float(g.monto),
                "fecha": str(g.fecha)
            }
            for g in gastos
        ]
    }


@router.get("/{id}")
async def consulta_gasto(id: int, db: Session = Depends(get_db)):
    gasto = db.query(GastoDB).filter(GastoDB.id == id).first()
    if not gasto:
        raise HTTPException(status_code=404, detail="Gasto no encontrado")
    return {
        "status": "200",
        "gasto": {
            "id": gasto.id,
            "usuario_id": gasto.usuario_id,
            "categoria_id": gasto.categoria_id,
            "descripcion": gasto.descripcion,
            "monto": float(gasto.monto),
            "fecha": str(gasto.fecha)
        }
    }


# ─── GET: Gastos por usuario ──────────────────────────────────────────────────

@router.get("/usuario/{usuario_id}")
async def gastos_por_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    gastos = db.query(GastoDB).filter(GastoDB.usuario_id == usuario_id).all()
    total_monto = sum(float(g.monto) for g in gastos)

    return {
        "status": "200",
        "usuario": usuario.nombre,
        "total_gastos": len(gastos),
        "monto_total": round(total_monto, 2),
        "gastos": [
            {
                "id": g.id,
                "categoria_id": g.categoria_id,
                "descripcion": g.descripcion,
                "monto": float(g.monto),
                "fecha": str(g.fecha)
            }
            for g in gastos
        ]
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
async def crear_gasto(datos: GastoCreate, db: Session = Depends(get_db)):
    # Verificar que el usuario existe
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id == datos.usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Verificar que la categoría existe
    categoria = db.query(CategoriaDB).filter(CategoriaDB.id == datos.categoria_id).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")

    nuevo = GastoDB(
        usuario_id=datos.usuario_id,
        categoria_id=datos.categoria_id,
        descripcion=datos.descripcion,
        monto=datos.monto,
        fecha=datos.fecha
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return {
        "mensaje": "Gasto registrado exitosamente",
        "gasto": {
            "id": nuevo.id,
            "usuario_id": nuevo.usuario_id,
            "descripcion": nuevo.descripcion,
            "monto": float(nuevo.monto),
            "fecha": str(nuevo.fecha)
        }
    }


@router.put("/{id}")
async def actualizar_gasto(id: int, datos: GastoCreate, db: Session = Depends(get_db)):
    gasto = db.query(GastoDB).filter(GastoDB.id == id).first()
    if not gasto:
        raise HTTPException(status_code=404, detail="Gasto no encontrado")

    gasto.usuario_id = datos.usuario_id
    gasto.categoria_id = datos.categoria_id
    gasto.descripcion = datos.descripcion
    gasto.monto = datos.monto
    gasto.fecha = datos.fecha

    db.commit()
    db.refresh(gasto)

    return {
        "mensaje": "Gasto actualizado",
        "gasto": {
            "id": gasto.id,
            "descripcion": gasto.descripcion,
            "monto": float(gasto.monto),
            "fecha": str(gasto.fecha)
        }
    }


@router.patch("/{id}")
async def actualizar_gasto_parcial(id: int, datos: GastoUpdate, db: Session = Depends(get_db)):
    gasto = db.query(GastoDB).filter(GastoDB.id == id).first()
    if not gasto:
        raise HTTPException(status_code=404, detail="Gasto no encontrado")

    campos = datos.model_dump(exclude_unset=True)
    for campo, valor in campos.items():
        setattr(gasto, campo, valor)

    db.commit()
    db.refresh(gasto)

    return {
        "mensaje": "Gasto actualizado parcialmente",
        "gasto": {
            "id": gasto.id,
            "descripcion": gasto.descripcion,
            "monto": float(gasto.monto),
            "fecha": str(gasto.fecha)
        }
    }


@router.delete("/{id}")
async def eliminar_gasto(
    id: int,
    usuarioAuth: str = Depends(verificar_peticion),
    db: Session = Depends(get_db)
):
    gasto = db.query(GastoDB).filter(GastoDB.id == id).first()
    if not gasto:
        raise HTTPException(status_code=404, detail="Gasto no encontrado")

    db.delete(gasto)
    db.commit()

    return {
        "mensaje": f"Gasto ID:{id} eliminado por {usuarioAuth}",
        "status": "200"
    }
