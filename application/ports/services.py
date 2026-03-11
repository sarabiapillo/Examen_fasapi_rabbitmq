"""Ports (Interfaces) - Servicios abstractos"""
from abc import ABC, abstractmethod
from typing import Optional
from core.domain.entities import OrdenProduccionEntity
from datetime import datetime


class MessageBrokerService(ABC):
    """Interfaz para servicio de mensajería (RabbitMQ)"""
    
    @abstractmethod
    async def publish(self, action: str, data: dict) -> bool:
        """Publicar un mensaje"""
        pass
    
    @abstractmethod
    async def setup(self):
        """Configurar exchange y queue"""
        pass


class DocumentGeneratorService(ABC):
    """Interfaz para servicio de generación de documentos"""
    
    @abstractmethod
    def generar_hoja_ruta(self, producto: str, cantidad: int) -> str:
        """Generar hoja de ruta de fabricación"""
        pass
    
    @abstractmethod
    def generar_archivo_tex(
        self,
        idOrden: str,
        producto: str,
        cantidad: int,
        estado: str,
        hoja_ruta: Optional[str] = None,
        fecha_creacion: Optional[datetime] = None
    ) -> str:
        """Generar archivo .tex con la orden"""
        pass
