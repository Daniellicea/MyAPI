from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import usuarios, bancos, deudas, gastos, varios
from app.data.db import engine, Base

# Importar todos los modelos para que SQLAlchemy los registre
from app.data import usuario, banco, deuda, gasto  # noqa: F401

# Crear todas las tablas automáticamente
Base.metadata.create_all(bind=engine)

# Instancia del servidor FastAPI
app = FastAPI(
    title="Widata API",
    description="API REST para gestión financiera - Instituciones, Usuarios, Créditos y Gastos. "
                "Desarrollado con FastAPI + PostgreSQL + SQLAlchemy. "
                "Sincronizado con Pi_widata (Flask). "
                "Autor: Sánchez Linares José Ángel",
    version="2.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS para permitir conexiones del cliente Flask (Pi_widata)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(varios.routerV)
app.include_router(usuarios.router)
app.include_router(bancos.router)
app.include_router(deudas.router)
app.include_router(gastos.router)


@app.get("/", tags=["Root"])
async def root():
    return {
        "mensaje": "Bienvenido a Widata API v2.0",
        "documentacion": "/docs",
        "endpoints": {
            "usuarios": "/v1/usuarios",
            "instituciones": "/v1/instituciones",
            "tipos_institucion": "/v1/instituciones/tipos",
            "creditos": "/v1/creditos",
            "gastos": "/v1/gastos",
            "categorias_gasto": "/v1/gastos/categorias"
        }
    }
