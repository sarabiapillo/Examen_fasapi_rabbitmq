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
    """Schema para crear una nueva orden de producción"""
    idOrden: str = Field(..., min_length=1, max_length=100, description="ID único de la orden")
    producto: str = Field(..., min_length=1, max_length=255, description="Nombre del producto")
    cantidad: int = Field(..., gt=0, description="Cantidad a producir (debe ser mayor a 0)")
    
    @validator('cantidad')
    def validar_cantidad(cls, v):
        if v <= 0:
            raise ValueError('La cantidad debe ser mayor a 0')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "idOrden": "ORD-2024-001",
                "producto": "Tornillo M8x20",
                "cantidad": 1000
            }
        }


class OrdenProduccionUpdate(BaseModel):
    """Schema para actualizar una orden de producción"""
    producto: Optional[str] = Field(None, min_length=1, max_length=255)
    cantidad: Optional[int] = Field(None, gt=0)
    estado: Optional[EstadoOrdenEnum] = None
    
    @validator('cantidad')
    def validar_cantidad(cls, v):
        if v is not None and v <= 0:
            raise ValueError('La cantidad debe ser mayor a 0')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "producto": "Tornillo M8x25",
                "cantidad": 1500,
                "estado": "en_proceso"
            }
        }


class OrdenProduccionResponse(BaseModel):
    """Schema para respuesta de orden de producción"""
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
        json_schema_extra = {
            "example": {
                "id": 1,
                "idOrden": "ORD-2024-001",
                "producto": "Tornillo M8x20",
                "cantidad": 1000,
                "estado": "pendiente",
                "hoja_ruta": "{\"pasos\": [\"Corte\", \"Roscado\", \"Acabado\"]}",
                "archivo_tex": "/app/ordenes_tex/ORD-2024-001.tex",
                "fecha_creacion": "2024-01-15T10:30:00",
                "fecha_actualizacion": "2024-01-15T10:30:00"
            }
        }


class MessageResponse(BaseModel):
    """Schema para mensajes de respuesta generales"""
    message: str
    data: Optional[dict] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Orden enviada a RabbitMQ para procesamiento",
                "data": {"idOrden": "ORD-2024-001", "queue": "ordenes_produccion"}
            }
        }
