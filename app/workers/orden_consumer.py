import json
import pika
import logging
import time
from sqlalchemy.orm import Session
from datetime import datetime

from core.config.settings import get_settings
from infrastructure.database import SessionLocal
from infrastructure.database.models import OrdenProduccionModel, EstadoOrdenDB
from infrastructure.adapters.documents import LaTeXDocumentGenerator

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()
document_generator = LaTeXDocumentGenerator()


class OrdenProduccionConsumer:
    """Worker que consume mensajes de RabbitMQ e inserta órdenes en MySQL"""
    
    def __init__(self):
        self.host = settings.RABBITMQ_HOST
        self.port = settings.RABBITMQ_PORT
        self.user = settings.RABBITMQ_USER
        self.password = settings.RABBITMQ_PASSWORD
        self.queue = settings.RABBITMQ_QUEUE
        self.exchange = "ordenes_exchange"
        
    def get_connection(self):
        """Crear conexión a RabbitMQ con reintentos"""
        max_retries = 5
        retry_delay = 5
        
        for attempt in range(max_retries):
            try:
                credentials = pika.PlainCredentials(self.user, self.password)
                parameters = pika.ConnectionParameters(
                    host=self.host,
                    port=self.port,
                    credentials=credentials,
                    heartbeat=600,
                    blocked_connection_timeout=300
                )
                connection = pika.BlockingConnection(parameters)
                logger.info("Conexión exitosa a RabbitMQ")
                return connection
            except Exception as e:
                logger.warning(f"Intento {attempt + 1}/{max_retries} fallido: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    raise
    
    def process_create_orden(self, data: dict, db: Session):
        """Procesar creación de orden de producción"""
        try:
            # Verificar si ya existe
            existing = db.query(OrdenProduccionModel).filter(
                OrdenProduccionModel.idOrden == data['idOrden']
            ).first()
            
            if existing:
                logger.warning(f"Orden {data['idOrden']} ya existe")
                return
            
            # Generar hoja de ruta
            hoja_ruta = document_generator.generar_hoja_ruta(data['producto'], data['cantidad'])
            
            # Crear nueva orden
            nueva_orden = OrdenProduccionModel(
                idOrden=data['idOrden'],
                producto=data['producto'],
                cantidad=data['cantidad'],
                estado=EstadoOrdenDB.PENDIENTE,
                hoja_ruta=hoja_ruta
            )
            
            db.add(nueva_orden)
            db.commit()
            db.refresh(nueva_orden)
            
            # Generar archivo .tex
            archivo_tex = document_generator.generar_archivo_tex(
                idOrden=nueva_orden.idOrden,
                producto=nueva_orden.producto,
                cantidad=nueva_orden.cantidad,
                estado=nueva_orden.estado.value,
                hoja_ruta=nueva_orden.hoja_ruta,
                fecha_creacion=nueva_orden.fecha_creacion
            )
            
            # Actualizar con la ruta del archivo
            nueva_orden.archivo_tex = archivo_tex
            db.commit()
            
            logger.info(f"✅ Orden {nueva_orden.idOrden} creada exitosamente. Archivo: {archivo_tex}")
            
        except Exception as e:
            logger.error(f"❌ Error procesando CREATE: {e}")
            db.rollback()
            raise
    
    def process_update_orden(self, data: dict, db: Session):
        """Procesar actualización de orden de producción"""
        try:
            orden = db.query(OrdenProduccionModel).filter(
                OrdenProduccionModel.idOrden == data['idOrden']
            ).first()
            
            if not orden:
                logger.warning(f"Orden {data['idOrden']} no encontrada para actualizar")
                return
            
            # Actualizar campos si están presentes
            if 'producto' in data:
                orden.producto = data['producto']
            if 'cantidad' in data:
                orden.cantidad = data['cantidad']
            if 'estado' in data:
                orden.estado = EstadoOrdenDB(data['estado'])
            
            # Regenerar hoja de ruta si cambió producto o cantidad
            if 'producto' in data or 'cantidad' in data:
                orden.hoja_ruta = document_generator.generar_hoja_ruta(orden.producto, orden.cantidad)
            
            db.commit()
            db.refresh(orden)
            
            # Regenerar archivo .tex
            archivo_tex = document_generator.generar_archivo_tex(
                idOrden=orden.idOrden,
                producto=orden.producto,
                cantidad=orden.cantidad,
                estado=orden.estado.value,
                hoja_ruta=orden.hoja_ruta,
                fecha_creacion=orden.fecha_creacion
            )
            
            orden.archivo_tex = archivo_tex
            db.commit()
            
            logger.info(f"✅ Orden {orden.idOrden} actualizada exitosamente")
            
        except Exception as e:
            logger.error(f"❌ Error procesando UPDATE: {e}")
            db.rollback()
            raise
    
    def callback(self, ch, method, properties, body):
        """Callback que se ejecuta al recibir un mensaje"""
        db = SessionLocal()
        try:
            # Parsear mensaje
            message = json.loads(body)
            action = message.get('action')
            data = message.get('data')
            
            logger.info(f"📨 Mensaje recibido - Action: {action}, Data: {data}")
            
            # Procesar según la acción
            if action == 'CREATE':
                self.process_create_orden(data, db)
            elif action == 'UPDATE':
                self.process_update_orden(data, db)
            else:
                logger.warning(f"Acción desconocida: {action}")
            
            # Confirmar mensaje procesado
            ch.basic_ack(delivery_tag=method.delivery_tag)
            
        except Exception as e:
            logger.error(f"❌ Error en callback: {e}")
            # Rechazar mensaje y no reencolar para evitar loops infinitos
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        finally:
            db.close()
    
    def start_consuming(self):
        """Iniciar consumo de mensajes"""
        connection = self.get_connection()
        channel = connection.channel()
        
        # Declarar exchange y queue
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
        
        # Configurar QoS - procesar un mensaje a la vez
        channel.basic_qos(prefetch_count=1)
        
        # Iniciar consumo
        channel.basic_consume(
            queue=self.queue,
            on_message_callback=self.callback
        )
        
        logger.info(f"🚀 Worker iniciado. Esperando mensajes en cola '{self.queue}'...")
        logger.info("Presiona CTRL+C para detener")
        
        try:
            channel.start_consuming()
        except KeyboardInterrupt:
            logger.info("🛑 Deteniendo worker...")
            channel.stop_consuming()
        finally:
            connection.close()


if __name__ == '__main__':
    # Esperar a que RabbitMQ esté listo
    logger.info("Esperando a que RabbitMQ esté disponible...")
    time.sleep(10)
    
    # Iniciar consumer
    consumer = OrdenProduccionConsumer()
    consumer.start_consuming()
