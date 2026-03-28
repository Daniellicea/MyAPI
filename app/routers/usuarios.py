from fastapi import status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session

from app.data.db import get_db
from app.data.usuario import Usuario as UsuarioDB
from app.models.usuarios import UsuarioCreate, UsuarioUpdate
from app.security.auth import verificar_peticion

router = APIRouter(
    prefix="/v1/usuarios",
    tags=["Usuarios"]
)


# ─── GET: Obtener todos los usuarios ──────────────────────────────────────────

@router.get("/")
async def leer_usuarios(db: Session = Depends(get_db)):
    usuarios = db.query(UsuarioDB).all()
    return {
        "status": "200",
        "total": len(usuarios),
        "usuarios": [
            {
                "id": u.id,
                "nombre": u.nombre,
                "apellidos": u.apellidos,
                "edad": u.edad,
                "telefono": u.telefono,
                "email": u.email,
                "fecha_registro": str(u.fecha_registro) if u.fecha_registro else None
            }
            for u in usuarios
        ]
    }


# ─── GET: Obtener un usuario por ID ───────────────────────────────────────────

@router.get("/{id}")
async def consulta_uno(id: int, db: Session = Depends(get_db)):
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id == id).first()

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    return {
        "status": "200",
        "usuario": {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "apellidos": usuario.apellidos,
            "edad": usuario.edad,
            "telefono": usuario.telefono,
            "email": usuario.email,
            "fecha_registro": str(usuario.fecha_registro) if usuario.fecha_registro else None
        }
    }


# ─── POST: Crear usuario ──────────────────────────────────────────────────────

@router.post("/", status_code=status.HTTP_201_CREATED)
async def agregar_usuario(datos: UsuarioCreate, db: Session = Depends(get_db)):
    # Verificar si el email ya existe
    existente = db.query(UsuarioDB).filter(UsuarioDB.email == datos.email).first()
    if existente:
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    usuario_nuevo = UsuarioDB(
        nombre=datos.nombre,
        apellidos=datos.apellidos,
        edad=datos.edad,
        telefono=datos.telefono,
        email=datos.email,
        password_hash=datos.password_hash
    )

    db.add(usuario_nuevo)
    db.commit()
    db.refresh(usuario_nuevo)

    return {
        "mensaje": "Usuario creado exitosamente",
        "usuario": {
            "id": usuario_nuevo.id,
            "nombre": usuario_nuevo.nombre,
            "apellidos": usuario_nuevo.apellidos,
            "edad": usuario_nuevo.edad,
            "email": usuario_nuevo.email
        }
    }


# ─── PUT: Actualizar usuario completo ─────────────────────────────────────────

@router.put("/{id}")
async def actualizar_usuario(id: int, datos: UsuarioCreate, db: Session = Depends(get_db)):
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id == id).first()

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    usuario.nombre = datos.nombre
    usuario.apellidos = datos.apellidos
    usuario.edad = datos.edad
    usuario.telefono = datos.telefono
    usuario.email = datos.email
    usuario.password_hash = datos.password_hash

    db.commit()
    db.refresh(usuario)

    return {
        "mensaje": "Usuario actualizado",
        "usuario": {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "apellidos": usuario.apellidos,
            "edad": usuario.edad,
            "email": usuario.email
        }
    }


# ─── PATCH: Actualizar usuario parcial ────────────────────────────────────────

@router.patch("/{id}")
async def actualizar_parcial(id: int, datos: UsuarioUpdate, db: Session = Depends(get_db)):
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id == id).first()

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    campos = datos.model_dump(exclude_unset=True)
    for campo, valor in campos.items():
        setattr(usuario, campo, valor)

    db.commit()
    db.refresh(usuario)

    return {
        "mensaje": "Usuario actualizado parcialmente",
        "usuario": {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "apellidos": usuario.apellidos,
            "edad": usuario.edad,
            "email": usuario.email
        }
    }


# ─── DELETE: Eliminar usuario (requiere autenticación) ────────────────────────

@router.delete("/{id}")
async def eliminar_usuario(
    id: int,
    usuarioAuth: str = Depends(verificar_peticion),
    db: Session = Depends(get_db)
):
    usuario = db.query(UsuarioDB).filter(UsuarioDB.id == id).first()

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    db.delete(usuario)
    db.commit()

    return {
        "mensaje": f"Usuario '{usuario.nombre}' eliminado por {usuarioAuth}",
        "status": "200"
    }
