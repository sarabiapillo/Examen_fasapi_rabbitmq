"""Schemas Pydantic para la API"""
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional
from enum import Enum


class EstadoOrdenEnum(str, Enum):
    PENDIENTE = "pendiente"
    EN_PROCESO = "en_proceso"
    COMPLETADA = "completada"
    CANCELADA = "cancelada"


class OrdenProduccionCreate(BaseModel):
    """Schema para crear orden"""
    idOrden: str = Field(..., min_length=1, max_length=100)
    producto: str = Field(..., min_length=1, max_length=255)
    cantidad: int = Field(..., gt=0)
    
    class Config:
        json_schema_extra = {
            "example": {
                "idOrden": "ORD-2024-001",
                "producto": "Tornillo M8x20",
                "cantidad": 1000
            }
        }


class OrdenProduccionUpdate(BaseModel):
    """Schema para actualizar orden"""
    producto: Optional[str] = Field(None, min_length=1, max_length=255)
    cantidad: Optional[int] = Field(None, gt=0)
    estado: Optional[EstadoOrdenEnum] = None


class OrdenProduccionResponse(BaseModel):
    """Schema de respuesta"""
    id: int
    idOrden: str
    producto: str
    cantidad: int
    estado: EstadoOrdenEnum
    hoja_ruta: Optional[str] = None
    archivo_tex: Optional[str] = None
    fecha_creacion: datetime
    fecha_actualizacion: datetime
    
    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    """Respuesta genérica"""
    message: str
    data: Optional[dict] = None
