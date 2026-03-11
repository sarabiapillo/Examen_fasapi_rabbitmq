"""Caso de Uso: Actualizar Orden de Producción"""
from typing import Optional
from core.domain.entities import OrdenProduccionEntity, EstadoOrden
from application.ports.repositories import OrdenProduccionRepository
from application.ports.services import MessageBrokerService
from core.domain.exceptions import OrdenNotFoundException


class UpdateOrdenUseCase:
    """Caso de uso para actualizar una orden de producción"""
    
    def __init__(
        self,
        repository: OrdenProduccionRepository,
        message_broker: MessageBrokerService
    ):
        self.repository = repository
        self.message_broker = message_broker
    
    async def execute(
        self,
        idOrden: str,
        producto: Optional[str] = None,
        cantidad: Optional[int] = None,
        estado: Optional[EstadoOrden] = None
    ) -> dict:
        """Ejecutar caso de uso: actualizar orden"""
        # Verificar que exista
        orden = await self.repository.find_by_id_orden(idOrden)
        
        if not orden:
            raise OrdenNotFoundException(idOrden)
        
        # Preparar datos de actualización
        update_data = {"idOrden": idOrden}
        
        if producto is not None:
            update_data["producto"] = producto
        if cantidad is not None:
            update_data["cantidad"] = cantidad
        if estado is not None:
            update_data["estado"] = estado.value
        
        # Publicar mensaje para procesamiento asíncrono
        success = await self.message_broker.publish("UPDATE", update_data)
        
        if not success:
            raise Exception("Error al publicar mensaje en RabbitMQ")
        
        return {
            "message": f"Actualización de orden '{idOrden}' enviada a RabbitMQ",
            "data": update_data
        }
