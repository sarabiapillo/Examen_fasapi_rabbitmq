"""Caso de Uso: Obtener Orden de Producción"""
from typing import Optional
from core.domain.entities import OrdenProduccionEntity
from application.ports.repositories import OrdenProduccionRepository
from core.domain.exceptions import OrdenNotFoundException


class GetOrdenUseCase:
    """Caso de uso para obtener una orden de producción"""
    
    def __init__(self, repository: OrdenProduccionRepository):
        self.repository = repository
    
    async def execute(self, idOrden: str) -> OrdenProduccionEntity:
        """Ejecutar caso de uso: obtener orden por ID"""
        orden = await self.repository.find_by_id_orden(idOrden)
        
        if not orden:
            raise OrdenNotFoundException(idOrden)
        
        return orden
