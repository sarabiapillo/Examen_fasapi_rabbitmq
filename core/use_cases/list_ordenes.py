"""Caso de Uso: Listar Órdenes de Producción"""
from typing import List, Optional
from core.domain.entities import OrdenProduccionEntity, EstadoOrden
from application.ports.repositories import OrdenProduccionRepository


class ListOrdenesUseCase:
    """Caso de uso para listar órdenes de producción"""
    
    def __init__(self, repository: OrdenProduccionRepository):
        self.repository = repository
    
    async def execute(
        self,
        skip: int = 0,
        limit: int = 100,
        estado: Optional[EstadoOrden] = None
    ) -> List[OrdenProduccionEntity]:
        """Ejecutar caso de uso: listar órdenes"""
        return await self.repository.find_all(skip=skip, limit=limit, estado=estado)
