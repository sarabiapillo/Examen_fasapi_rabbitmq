"""Modelos de base de datos con SQLAlchemy"""
from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import enum

from core.config.settings import get_settings

settings = get_settings()

# Crear engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=True
)

# SessionLocal
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base
Base = declarative_base()


class EstadoOrdenDB(str, enum.Enum):
    """Estados de orden para la base de datos"""
    PENDIENTE = "pendiente"
    EN_PROCESO = "en_proceso"
    COMPLETADA = "completada"
    CANCELADA = "cancelada"


class OrdenProduccionModel(Base):
    """Modelo de base de datos para OrdenProduccion"""
    __tablename__ = "ordenes_produccion"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    idOrden = Column(String(100), unique=True, nullable=False, index=True)
    producto = Column(String(255), nullable=False)
    cantidad = Column(Integer, nullable=False)
    estado = Column(Enum(EstadoOrdenDB), default=EstadoOrdenDB.PENDIENTE, nullable=False)
    hoja_ruta = Column(Text, nullable=True)
    archivo_tex = Column(String(500), nullable=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow, nullable=False)
    fecha_actualizacion = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<OrdenProduccionModel(idOrden='{self.idOrden}', producto='{self.producto}')>"


def init_db():
    """Inicializar base de datos"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Obtener sesión de base de datos"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
