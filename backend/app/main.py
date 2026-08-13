from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .database import engine
from .routers import products, lots, suppliers

# Crea las tablas en la BD si no existen (en producción se recomienda usar Alembic)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Inventario y Control de Vencimientos",
    description="API para gestión de productos, lotes y alertas de vencimiento",
    version="0.1.0",
)

# Permite que el frontend (React) consuma la API desde otro origen
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en producción: restringir al dominio real del frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(lots.router)
app.include_router(suppliers.router)


@app.get("/")
def root():
    return {"status": "ok", "message": "API de Inventario funcionando"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
