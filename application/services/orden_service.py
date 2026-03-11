"""Servicio de aplicación para órdenes de producción"""
from typing import List, Optional
from core.domain.entities import OrdenProduccionEntity, EstadoOrden
from core.use_cases import (
    CreateOrdenUseCase,
    GetOrdenUseCase,
    UpdateOrdenUseCase,
    ListOrdenesUseCase
)
from application.ports.repositories import OrdenProduccionRepository
from application.ports.services import MessageBrokerService, DocumentGeneratorService


class OrdenProduccionService:
    """Servicio de aplicación que coordina los casos de uso"""
    
    def __init__(
        self,
        repository: OrdenProduccionRepository,
        message_broker: MessageBrokerService,
        document_generator: DocumentGeneratorService
    ):
        self.repository = repository
        self.message_broker = message_broker
        self.document_generator = document_generator
        
        # Casos de uso
        self.create_use_case = CreateOrdenUseCase(
            repository, message_broker, document_generator
        )
        self.get_use_case = GetOrdenUseCase(repository)
        self.update_use_case = UpdateOrdenUseCase(repository, message_broker)
        self.list_use_case = ListOrdenesUseCase(repository)
    
    async def crear_orden(self, idOrden: str, producto: str, cantidad: int) -> dict:
        """Crear nueva orden de producción"""
        return await self.create_use_case.execute(idOrden, producto, cantidad)
    
    async def obtener_orden(self, idOrden: str) -> OrdenProduccionEntity:
        """Obtener orden por ID"""
        return await self.get_use_case.execute(idOrden)
    
    async def listar_ordenes(
        self,
        skip: int = 0,
        limit: int = 100,
        estado: Optional[EstadoOrden] = None
    ) -> List[OrdenProduccionEntity]:
        """Listar órdenes con filtros"""
        return await self.list_use_case.execute(skip, limit, estado)
    
    async def actualizar_orden(
        self,
        idOrden: str,
        producto: Optional[str] = None,
        cantidad: Optional[int] = None,
        estado: Optional[EstadoOrden] = None
    ) -> dict:
        """Actualizar orden existente"""
        return await self.update_use_case.execute(idOrden, producto, cantidad, estado)
