# Sistema de Inventario y Control de Vencimientos

API backend para gestionar inventario por lotes, con alertas automáticas de vencimiento
por semáforo (verde/amarillo/naranja/rojo). Pensado para minimarkets, almacenes y
negocios con productos perecederos.

## Estado del proyecto

**Fase 1 (MVP) — en construcción**

- [x] Modelos de base de datos (productos, lotes, proveedores, alertas)
- [x] API REST para productos (CRUD + búsqueda por código de barras)
- [x] API REST para lotes (CRUD + cálculo de semáforo + estrategia FIFO)
- [x] API REST para proveedores
- [ ] Notificaciones automáticas diarias (WhatsApp/email)
- [ ] Job programado para revisar vencimientos (cron/Celery)
- [ ] Frontend (dashboard React)

## Stack

- **Backend:** FastAPI + SQLAlchemy
- **Base de datos:** PostgreSQL
- **Frontend:** React (próximo paso)

## Cómo correrlo localmente

### Opción A: con Docker (recomendado)

```bash
docker-compose up --build
```

La API queda disponible en `http://localhost:8000`
Documentación interactiva (Swagger): `http://localhost:8000/docs`

### Opción B: manual

```bash
cd backend
pip install -r requirements.txt

# Necesitas PostgreSQL corriendo localmente, o cambia DATABASE_URL
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/inventario_db"

uvicorn app.main:app --reload
```

## Estructura del proyecto

```
inventory-system/
├── backend/
│   ├── app/
│   │   ├── main.py          # App principal, registra rutas y CORS
│   │   ├── database.py      # Conexión a PostgreSQL
│   │   ├── models.py        # Modelos SQLAlchemy (products, lots, suppliers, alerts)
│   │   ├── schemas.py       # Schemas Pydantic (validación de entrada/salida)
│   │   ├── logic.py         # Lógica del semáforo de vencimientos
│   │   └── routers/
│   │       ├── products.py
│   │       ├── lots.py
│   │       └── suppliers.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Lógica del semáforo

| Estado | Días para vencer | Acción sugerida |
|--------|-------------------|------------------|
| 🟢 Normal | Más de 30 días | Sin acción |
| 🟡 Temprana | 15-30 días | Promoción o descuento liviano |
| 🟠 Crítica | 7-14 días | Liquidación o remate |
| 🔴 Vencido | 6 días o menos / vencido | Retirar de vitrina, gestionar devolución |

## Próximos pasos

1. Job diario que recorra los lotes y genere registros en `alerts`
2. Integración de notificaciones por WhatsApp (API de Twilio o similar) y email
3. Frontend con dashboard, tabla de productos con semáforo visual, y escáner de código de barras
4. Endpoint de reportes de mermas
