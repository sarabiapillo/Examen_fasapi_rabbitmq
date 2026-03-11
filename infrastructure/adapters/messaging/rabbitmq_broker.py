"""Implementación del servicio de mensajería RabbitMQ"""
import json
import pika
import logging
from typing import Optional

from application.ports.services import MessageBrokerService
from core.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class RabbitMQMessageBroker(MessageBrokerService):
    """Implementación de MessageBrokerService usando RabbitMQ"""
    
    def __init__(self):
        self.host = settings.RABBITMQ_HOST
        self.port = settings.RABBITMQ_PORT
        self.user = settings.RABBITMQ_USER
        self.password = settings.RABBITMQ_PASSWORD
        self.queue = settings.RABBITMQ_QUEUE
        self.exchange = "ordenes_exchange"
    
    def _get_connection(self):
        """Crear conexión a RabbitMQ"""
        credentials = pika.PlainCredentials(self.user, self.password)
        parameters = pika.ConnectionParameters(
            host=self.host,
            port=self.port,
            credentials=credentials,
            heartbeat=600,
            blocked_connection_timeout=300
        )
        return pika.BlockingConnection(parameters)
    
    async def setup(self):
        """Configurar exchange y queue"""
        try:
            connection = self._get_connection()
            channel = connection.channel()
            
            channel.exchange_declare(
                exchange=self.exchange,
                exchange_type='direct',
                durable=True
            )
            
            channel.queue_declare(queue=self.queue, durable=True)
            
            channel.queue_bind(
                exchange=self.exchange,
                queue=self.queue,
                routing_key='orden_produccion'
            )
            
            connection.close()
            logger.info(f"RabbitMQ configurado: {self.exchange}/{self.queue}")
        except Exception as e:
            logger.error(f"Error configurando RabbitMQ: {e}")
            raise
    
    async def publish(self, action: str, data: dict) -> bool:
        """Publicar mensaje en RabbitMQ"""
        try:
            connection = self._get_connection()
            channel = connection.channel()
            
            message = {
                "action": action,
                "data": data
            }
            
            channel.basic_publish(
                exchange=self.exchange,
                routing_key='orden_produccion',
                body=json.dumps(message, default=str),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    content_type='application/json'
                )
            )
            
            connection.close()
            logger.info(f"Mensaje publicado: {action} - {data.get('idOrden')}")
            return True
            
        except Exception as e:
            logger.error(f"Error publicando mensaje: {e}")
            return False
