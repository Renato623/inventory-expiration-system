from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict

from .models import AlertStatus


# ---------- Supplier ----------
class SupplierBase(BaseModel):
    name: str
    contact_email: Optional[str] = None
    phone: Optional[str] = None
    return_policy_days: int = 0


class SupplierCreate(SupplierBase):
    pass


class SupplierOut(SupplierBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Product ----------
class ProductBase(BaseModel):
    sku: str
    barcode: Optional[str] = None
    name: str
    category: Optional[str] = None
    purchase_price: float = 0
    sale_price: float = 0
    min_stock: int = 0
    supplier_id: Optional[int] = None


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Lot ----------
class LotBase(BaseModel):
    product_id: int
    lot_number: Optional[str] = None
    quantity: int
    manufacture_date: Optional[date] = None
    expiration_date: date
    location: Optional[str] = None


class LotCreate(LotBase):
    pass


class LotOut(LotBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    days_to_expire: Optional[int] = None
    semaforo: Optional[str] = None


class LotWithProduct(LotOut):
    product: ProductOut


# ---------- Alert ----------
class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    lot_id: int
    alert_type: AlertStatus
    message: Optional[str] = None
    created_at: datetime
    notified: int
