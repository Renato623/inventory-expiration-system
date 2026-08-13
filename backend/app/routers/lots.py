from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas
from ..database import get_db
from ..logic import calcular_dias_para_vencer, calcular_semaforo

router = APIRouter(prefix="/lots", tags=["lots"])


def _enriquecer_lote(lot: models.Lot) -> schemas.LotOut:
    """Agrega días restantes y semáforo calculado al lote antes de devolverlo."""
    dias = calcular_dias_para_vencer(lot.expiration_date)
    estado = calcular_semaforo(dias)
    lot_out = schemas.LotOut.model_validate(lot)
    lot_out.days_to_expire = dias
    lot_out.semaforo = estado.value
    return lot_out


@router.post("/", response_model=schemas.LotOut)
def create_lot(lot: schemas.LotCreate, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(models.Product.id == lot.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="El producto asociado no existe")

    db_lot = models.Lot(**lot.model_dump())
    db.add(db_lot)
    db.commit()
    db.refresh(db_lot)
    return _enriquecer_lote(db_lot)


@router.get("/", response_model=List[schemas.LotOut])
def list_lots(db: Session = Depends(get_db)):
    """Lista todos los lotes ordenados por fecha de vencimiento (los más próximos primero)."""
    lots = db.query(models.Lot).order_by(models.Lot.expiration_date.asc()).all()
    return [_enriquecer_lote(l) for l in lots]


@router.get("/criticos", response_model=List[schemas.LotOut])
def list_lots_criticos(db: Session = Depends(get_db)):
    """Devuelve solo los lotes en estado crítico o vencido (para el dashboard/alertas)."""
    lots = db.query(models.Lot).order_by(models.Lot.expiration_date.asc()).all()
    enriquecidos = [_enriquecer_lote(l) for l in lots]
    return [l for l in enriquecidos if l.semaforo in ("critica", "vencido")]


@router.get("/{lot_id}", response_model=schemas.LotOut)
def get_lot(lot_id: int, db: Session = Depends(get_db)):
    lot = db.query(models.Lot).filter(models.Lot.id == lot_id).first()
    if not lot:
        raise HTTPException(status_code=404, detail="Lote no encontrado")
    return _enriquecer_lote(lot)


@router.put("/{lot_id}/quantity")
def update_quantity(lot_id: int, quantity: int, db: Session = Depends(get_db)):
    """Descuenta o ajusta stock de un lote (venta, merma, ajuste manual)."""
    lot = db.query(models.Lot).filter(models.Lot.id == lot_id).first()
    if not lot:
        raise HTTPException(status_code=404, detail="Lote no encontrado")
    if quantity < 0:
        raise HTTPException(status_code=400, detail="La cantidad no puede ser negativa")

    lot.quantity = quantity
    db.commit()
    db.refresh(lot)
    return _enriquecer_lote(lot)


@router.delete("/{lot_id}")
def delete_lot(lot_id: int, db: Session = Depends(get_db)):
    lot = db.query(models.Lot).filter(models.Lot.id == lot_id).first()
    if not lot:
        raise HTTPException(status_code=404, detail="Lote no encontrado")

    db.delete(lot)
    db.commit()
    return {"detail": "Lote eliminado"}


@router.get("/producto/{product_id}/fifo", response_model=List[schemas.LotOut])
def get_lots_fifo(product_id: int, db: Session = Depends(get_db)):
    """
    Estrategia FIFO: devuelve los lotes de un producto ordenados
    por fecha de vencimiento, para saber de cuál descontar primero al vender.
    """
    lots = (
        db.query(models.Lot)
        .filter(models.Lot.product_id == product_id, models.Lot.quantity > 0)
        .order_by(models.Lot.expiration_date.asc())
        .all()
    )
    return [_enriquecer_lote(l) for l in lots]
