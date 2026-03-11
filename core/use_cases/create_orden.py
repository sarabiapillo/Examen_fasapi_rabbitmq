"""Caso de Uso: Crear Orden de Producción"""
from typing import Optional
from core.domain.entities import OrdenProduccionEntity, EstadoOrden
from application.ports.repositories import OrdenProduccionRepository
from application.ports.services import MessageBrokerService, DocumentGeneratorService
from core.domain.exceptions import OrdenAlreadyExistsException


class CreateOrdenUseCase:
    """Caso de uso para crear una orden de producción"""
    
    def __init__(
        self,
        repository: OrdenProduccionRepository,
        message_broker: MessageBrokerService,
        document_generator: DocumentGeneratorService
    ):
        self.repository = repository
        self.message_broker = message_broker
        self.document_generator = document_generator
    
    async def execute(self, idOrden: str, producto: str, cantidad: int) -> dict:
        """
        Ejecutar caso de uso: crear orden de producción
        
        1. Validar que no exista
        2. Publicar en RabbitMQ
        3. Retornar confirmación
        """
        # Validar que no exista
        existing = await self.repository.find_by_id_orden(idOrden)
        if existing:
            raise OrdenAlreadyExistsException(idOrden)
        
        # Crear entidad
        orden = OrdenProduccionEntity(
            idOrden=idOrden,
            producto=producto,
            cantidad=cantidad,
            estado=EstadoOrden.PENDIENTE
        )
        
        # Publicar mensaje para procesamiento asíncrono
        message_data = {
            "idOrden": orden.idOrden,
            "producto": orden.producto,
            "cantidad": orden.cantidad
        }
        
        success = await self.message_broker.publish("CREATE", message_data)
        
        if not success:
            raise Exception("Error al publicar mensaje en RabbitMQ")
        
        return {
            "message": "Orden enviada a RabbitMQ para procesamiento",
            "data": message_data
        }
