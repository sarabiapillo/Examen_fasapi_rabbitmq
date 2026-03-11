"""Entidad OrdenProduccion - Dominio"""
from datetime import datetime
from typing import Optional
from enum import Enum


class EstadoOrden(str, Enum):
    """Estados posibles de una orden de producción"""
    PENDIENTE = "pendiente"
    EN_PROCESO = "en_proceso"
    COMPLETADA = "completada"
    CANCELADA = "cancelada"


class OrdenProduccionEntity:
    """Entidad del dominio: Orden de Producción"""
    
    def __init__(
        self,
        idOrden: str,
        producto: str,
        cantidad: int,
        estado: EstadoOrden = EstadoOrden.PENDIENTE,
        hoja_ruta: Optional[str] = None,
        archivo_tex: Optional[str] = None,
        id: Optional[int] = None,
        fecha_creacion: Optional[datetime] = None,
        fecha_actualizacion: Optional[datetime] = None
    ):
        self.id = id
        self.idOrden = idOrden
        self.producto = producto
        self.cantidad = cantidad
        self.estado = estado
        self.hoja_ruta = hoja_ruta
        self.archivo_tex = archivo_tex
        self.fecha_creacion = fecha_creacion or datetime.utcnow()
        self.fecha_actualizacion = fecha_actualizacion or datetime.utcnow()
        
        self._validate()
    
    def _validate(self):
        """Validar invariantes del dominio"""
        if not self.idOrden or len(self.idOrden.strip()) == 0:
            raise ValueError("idOrden no puede estar vacío")
        
        if not self.producto or len(self.producto.strip()) == 0:
            raise ValueError("producto no puede estar vacío")
        
        if self.cantidad <= 0:
            raise ValueError("cantidad debe ser mayor a 0")
    
    def actualizar_producto(self, producto: str):
        """Actualizar el producto"""
        if not producto or len(producto.strip()) == 0:
            raise ValueError("producto no puede estar vacío")
        self.producto = producto
        self.fecha_actualizacion = datetime.utcnow()
    
    def actualizar_cantidad(self, cantidad: int):
        """Actualizar la cantidad"""
        if cantidad <= 0:
            raise ValueError("cantidad debe ser mayor a 0")
        self.cantidad = cantidad
        self.fecha_actualizacion = datetime.utcnow()
    
    def cambiar_estado(self, nuevo_estado: EstadoOrden):
        """Cambiar el estado de la orden"""
        # Validar transiciones permitidas
        if self.estado == EstadoOrden.CANCELADA:
            raise ValueError("No se puede cambiar el estado de una orden cancelada")
        
        if self.estado == EstadoOrden.COMPLETADA and nuevo_estado != EstadoOrden.CANCELADA:
            raise ValueError("Solo se puede cancelar una orden completada")
        
        self.estado = nuevo_estado
        self.fecha_actualizacion = datetime.utcnow()
    
    def asignar_hoja_ruta(self, hoja_ruta: str):
        """Asignar hoja de ruta de fabricación"""
        self.hoja_ruta = hoja_ruta
        self.fecha_actualizacion = datetime.utcnow()
    
    def asignar_archivo_tex(self, archivo_tex: str):
        """Asignar ruta del archivo .tex generado"""
        self.archivo_tex = archivo_tex
        self.fecha_actualizacion = datetime.utcnow()
    
    def __repr__(self):
        return f"<OrdenProduccion(idOrden='{self.idOrden}', producto='{self.producto}', cantidad={self.cantidad}, estado='{self.estado}')>"
