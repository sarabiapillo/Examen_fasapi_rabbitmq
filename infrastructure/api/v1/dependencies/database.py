"""Dependencias de FastAPI"""
from sqlalchemy.orm import Session
from infrastructure.database import get_db, SessionLocal
from infrastructure.adapters.database import SQLAlchemyOrdenRepository
from infrastructure.adapters.messaging import RabbitMQMessageBroker
from infrastructure.adapters.documents import LaTeXDocumentGenerator
from application.services import OrdenProduccionService


def get_database() -> Session:
    """Obtener sesión de base de datos"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_orden_service(db: Session = None) -> OrdenProduccionService:
    """
    Obtener servicio de órdenes de producción con todas las dependencias inyectadas
    """
    if db is None:
        db = SessionLocal()
    
    # Crear adaptadores (implementaciones concretas)
    repository = SQLAlchemyOrdenRepository(db)
    message_broker = RabbitMQMessageBroker()
    document_generator = LaTeXDocumentGenerator()
    
    # Crear y retornar servicio
    return OrdenProduccionService(
        repository=repository,
        message_broker=message_broker,
        document_generator=document_generator
    )
