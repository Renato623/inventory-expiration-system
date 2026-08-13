import enum
from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime,
    ForeignKey, Enum as SqlEnum, Text
)
from sqlalchemy.orm import relationship

from .database import Base


class AlertStatus(str, enum.Enum):
    NORMAL = "normal"          # 🟢 más de 30 días
    TEMPRANA = "temprana"      # 🟡 15-30 días
    CRITICA = "critica"        # 🟠 7-14 días
    VENCIDO = "vencido"        # 🔴 1-6 días o ya venció


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    contact_email = Column(String(150))
    phone = Column(String(30))
    return_policy_days = Column(Integer, default=0)  # días para devolver producto vencido

    products = relationship("Product", back_populates="supplier")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, index=True)
    barcode = Column(String(50), unique=True, index=True, nullable=True)
    name = Column(String(200), nullable=False)
    category = Column(String(100))
    purchase_price = Column(Float, default=0)
    sale_price = Column(Float, default=0)
    min_stock = Column(Integer, default=0)  # umbral para alerta de stock mínimo

    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    supplier = relationship("Supplier", back_populates="products")

    lots = relationship("Lot", back_populates="product", cascade="all, delete-orphan")


class Lot(Base):
    __tablename__ = "lots"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    lot_number = Column(String(50))
    quantity = Column(Integer, nullable=False, default=0)
    manufacture_date = Column(Date, nullable=True)
    expiration_date = Column(Date, nullable=False, index=True)
    location = Column(String(100), nullable=True)  # estante/bodega
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="lots")
    alerts = relationship("Alert", back_populates="lot", cascade="all, delete-orphan")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    lot_id = Column(Integer, ForeignKey("lots.id"), nullable=False)
    alert_type = Column(SqlEnum(AlertStatus), nullable=False)
    message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    notified = Column(Integer, default=0)  # 0 = no notificado, 1 = notificado

    lot = relationship("Lot", back_populates="alerts")
