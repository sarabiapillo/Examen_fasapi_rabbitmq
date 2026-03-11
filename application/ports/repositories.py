"""Ports (Interfaces) - Repositorios abstractos"""
from abc import ABC, abstractmethod
from typing import List, Optional
from core.domain.entities import OrdenProduccionEntity, EstadoOrden


class OrdenProduccionRepository(ABC):
    """Interfaz del repositorio de órdenes de producción"""
    
    @abstractmethod
    async def save(self, orden: OrdenProduccionEntity) -> OrdenProduccionEntity:
        """Guardar una orden de producción"""
        pass
    
    @abstractmethod
    async def find_by_id_orden(self, idOrden: str) -> Optional[OrdenProduccionEntity]:
        """Buscar orden por su idOrden"""
        pass
    
    @abstractmethod
    async def find_by_id(self, id: int) -> Optional[OrdenProduccionEntity]:
        """Buscar orden por su ID de base de datos"""
        pass
    
    @abstractmethod
    async def find_all(
        self, 
        skip: int = 0, 
        limit: int = 100,
        estado: Optional[EstadoOrden] = None
    ) -> List[OrdenProduccionEntity]:
        """Listar órdenes con paginación y filtros"""
        pass
    
    @abstractmethod
    async def update(self, orden: OrdenProduccionEntity) -> OrdenProduccionEntity:
        """Actualizar una orden existente"""
        pass
    
    @abstractmethod
    async def delete(self, idOrden: str) -> bool:
        """Eliminar una orden"""
        pass
