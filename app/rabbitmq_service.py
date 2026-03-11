import json
import pika
import logging
from typing import Optional
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class RabbitMQService:
    """Servicio para manejar la conexión y publicación de mensajes a RabbitMQ"""
    
    def __init__(self):
        self.host = settings.RABBITMQ_HOST
        self.port = settings.RABBITMQ_PORT
        self.user = settings.RABBITMQ_USER
        self.password = settings.RABBITMQ_PASSWORD
        self.queue = settings.RABBITMQ_QUEUE
        self.exchange = "ordenes_exchange"
        
    def get_connection(self):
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
    
    def setup_queue(self):
        """Configurar exchange y queue en RabbitMQ"""
        try:
            connection = self.get_connection()
            channel = connection.channel()
            
            # Declarar exchange tipo 'direct'
            channel.exchange_declare(
                exchange=self.exchange,
                exchange_type='direct',
                durable=True
            )
            
            # Declarar cola durable
            channel.queue_declare(queue=self.queue, durable=True)
            
            # Vincular cola con exchange
            channel.queue_bind(
                exchange=self.exchange,
                queue=self.queue,
                routing_key='orden_produccion'
            )
            
            connection.close()
            logger.info(f"RabbitMQ configurado: Exchange={self.exchange}, Queue={self.queue}")
        except Exception as e:
            logger.error(f"Error configurando RabbitMQ: {e}")
            raise
    
    def publish_message(self, action: str, data: dict) -> bool:
        """
        Publicar mensaje en RabbitMQ
        
        Args:
            action: Tipo de acción (CREATE, UPDATE, GET)
            data: Datos de la orden de producción
            
        Returns:
            bool: True si se publicó correctamente
        """
        try:
            connection = self.get_connection()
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
                    delivery_mode=2,  # Mensaje persistente
                    content_type='application/json'
                )
            )
            
            connection.close()
            logger.info(f"Mensaje publicado en RabbitMQ - Action: {action}, idOrden: {data.get('idOrden')}")
            return True
            
        except Exception as e:
            logger.error(f"Error publicando mensaje en RabbitMQ: {e}")
            return False


# Instancia global del servicio
rabbitmq_service = RabbitMQService()
