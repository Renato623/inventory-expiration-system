"""
Lógica central del sistema: calcula en qué estado del semáforo
está cada lote según su fecha de vencimiento.

🟢 normal   -> más de 30 días para vencer
🟡 temprana -> 15 a 30 días
🟠 critica  -> 7 a 14 días
🔴 vencido  -> 6 días o menos, o ya vencido
"""

from datetime import date
from .models import AlertStatus


def calcular_dias_para_vencer(fecha_vencimiento: date) -> int:
    """Retorna días restantes (negativo si ya venció)."""
    hoy = date.today()
    return (fecha_vencimiento - hoy).days


def calcular_semaforo(dias: int) -> AlertStatus:
    """Traduce días restantes al estado del semáforo."""
    if dias > 30:
        return AlertStatus.NORMAL
    elif dias > 14:
        return AlertStatus.TEMPRANA
    elif dias > 6:
        return AlertStatus.CRITICA
    else:
        return AlertStatus.VENCIDO


def sugerencia_por_estado(estado: AlertStatus) -> str:
    """Mensaje accionable según el estado (lo que se manda en la notificación)."""
    mensajes = {
        AlertStatus.NORMAL: "Sin acción requerida.",
        AlertStatus.TEMPRANA: "Sugerencia: aplicar promoción o descuento liviano.",
        AlertStatus.CRITICA: "Sugerencia: liquidación o remate del producto.",
        AlertStatus.VENCIDO: "Acción: retirar de vitrina y gestionar devolución/recambio.",
    }
    return mensajes[estado]
