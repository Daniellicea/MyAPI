from fastapi import status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session

from app.data.db import get_db
from app.data.banco import Institucion as InstitucionDB, TipoInstitucion as TipoDB
from app.models.bancos import (
    InstitucionCreate, InstitucionUpdate,
    TipoInstitucionCreate, TipoInstitucionUpdate
)
from app.security.auth import verificar_peticion

router = APIRouter(
    prefix="/v1/instituciones",
    tags=["Instituciones"]
)


# ═══════════════════════════════════════════════════════════════════════════════
# TIPOS DE INSTITUCIÓN
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/tipos")
async def leer_tipos(db: Session = Depends(get_db)):
    tipos = db.query(TipoDB).all()
    return {
        "status": "200",
        "total": len(tipos),
        "tipos": [{"id": t.id, "nombre": t.nombre} for t in tipos]
    }


@router.get("/tipos/{id}")
async def consulta_tipo(id: int, db: Session = Depends(get_db)):
    tipo = db.query(TipoDB).filter(TipoDB.id == id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de institución no encontrado")
    return {"status": "200", "tipo": {"id": tipo.id, "nombre": tipo.nombre}}


@router.post("/tipos", status_code=status.HTTP_201_CREATED)
async def crear_tipo(datos: TipoInstitucionCreate, db: Session = Depends(get_db)):
    existente = db.query(TipoDB).filter(TipoDB.nombre == datos.nombre).first()
    if existente:
        raise HTTPException(status_code=400, detail="El tipo ya existe")
    nuevo = TipoDB(nombre=datos.nombre)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return {"mensaje": "Tipo de institución creado", "tipo": {"id": nuevo.id, "nombre": nuevo.nombre}}


@router.put("/tipos/{id}")
async def actualizar_tipo(id: int, datos: TipoInstitucionCreate, db: Session = Depends(get_db)):
    tipo = db.query(TipoDB).filter(TipoDB.id == id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de institución no encontrado")
    tipo.nombre = datos.nombre
    db.commit()
    db.refresh(tipo)
    return {"mensaje": "Tipo actualizado", "tipo": {"id": tipo.id, "nombre": tipo.nombre}}


@router.patch("/tipos/{id}")
async def actualizar_tipo_parcial(id: int, datos: TipoInstitucionUpdate, db: Session = Depends(get_db)):
    tipo = db.query(TipoDB).filter(TipoDB.id == id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de institución no encontrado")
    campos = datos.model_dump(exclude_unset=True)
    for campo, valor in campos.items():
        setattr(tipo, campo, valor)
    db.commit()
    db.refresh(tipo)
    return {"mensaje": "Tipo actualizado parcialmente", "tipo": {"id": tipo.id, "nombre": tipo.nombre}}


@router.delete("/tipos/{id}")
async def eliminar_tipo(
    id: int,
    usuarioAuth: str = Depends(verificar_peticion),
    db: Session = Depends(get_db)
):
    tipo = db.query(TipoDB).filter(TipoDB.id == id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de institución no encontrado")
    db.delete(tipo)
    db.commit()
    return {"mensaje": f"Tipo '{tipo.nombre}' eliminado por {usuarioAuth}", "status": "200"}


# ═══════════════════════════════════════════════════════════════════════════════
# INSTITUCIONES
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/")
async def leer_instituciones(db: Session = Depends(get_db)):
    instituciones = db.query(InstitucionDB).all()
    return {
        "status": "200",
        "total": len(instituciones),
        "instituciones": [
            {"id": i.id, "nombre": i.nombre, "tipo_id": i.tipo_id}
            for i in instituciones
        ]
    }


@router.get("/{id}")
async def consulta_institucion(id: int, db: Session = Depends(get_db)):
    inst = db.query(InstitucionDB).filter(InstitucionDB.id == id).first()
    if not inst:
        raise HTTPException(status_code=404, detail="Institución no encontrada")
    return {
        "status": "200",
        "institucion": {"id": inst.id, "nombre": inst.nombre, "tipo_id": inst.tipo_id}
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
async def crear_institucion(datos: InstitucionCreate, db: Session = Depends(get_db)):
    tipo = db.query(TipoDB).filter(TipoDB.id == datos.tipo_id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de institución no encontrado")
    existente = db.query(InstitucionDB).filter(InstitucionDB.nombre == datos.nombre).first()
    if existente:
        raise HTTPException(status_code=400, detail="La institución ya existe")
    nuevo = InstitucionDB(nombre=datos.nombre, tipo_id=datos.tipo_id)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return {
        "mensaje": "Institución creada exitosamente",
        "institucion": {"id": nuevo.id, "nombre": nuevo.nombre, "tipo_id": nuevo.tipo_id}
    }


@router.put("/{id}")
async def actualizar_institucion(id: int, datos: InstitucionCreate, db: Session = Depends(get_db)):
    inst = db.query(InstitucionDB).filter(InstitucionDB.id == id).first()
    if not inst:
        raise HTTPException(status_code=404, detail="Institución no encontrada")
    inst.nombre = datos.nombre
    inst.tipo_id = datos.tipo_id
    db.commit()
    db.refresh(inst)
    return {
        "mensaje": "Institución actualizada",
        "institucion": {"id": inst.id, "nombre": inst.nombre, "tipo_id": inst.tipo_id}
    }


@router.patch("/{id}")
async def actualizar_institucion_parcial(id: int, datos: InstitucionUpdate, db: Session = Depends(get_db)):
    inst = db.query(InstitucionDB).filter(InstitucionDB.id == id).first()
    if not inst:
        raise HTTPException(status_code=404, detail="Institución no encontrada")
    campos = datos.model_dump(exclude_unset=True)
    for campo, valor in campos.items():
        setattr(inst, campo, valor)
    db.commit()
    db.refresh(inst)
    return {
        "mensaje": "Institución actualizada parcialmente",
        "institucion": {"id": inst.id, "nombre": inst.nombre, "tipo_id": inst.tipo_id}
    }


@router.delete("/{id}")
async def eliminar_institucion(
    id: int,
    usuarioAuth: str = Depends(verificar_peticion),
    db: Session = Depends(get_db)
):
    inst = db.query(InstitucionDB).filter(InstitucionDB.id == id).first()
    if not inst:
        raise HTTPException(status_code=404, detail="Institución no encontrada")
    db.delete(inst)
    db.commit()
    return {"mensaje": f"Institución '{inst.nombre}' eliminada por {usuarioAuth}", "status": "200"}
