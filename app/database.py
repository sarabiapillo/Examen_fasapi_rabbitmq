from sqlalchemy import create_engine, Column, Integer, String, DateTime, Enum, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import enum
from app.config import get_settings

settings = get_settings()

# Crear engine de SQLAlchemy
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=True
)

# Crear SessionLocal
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para modelos
Base = declarative_base()


class EstadoOrden(str, enum.Enum):
    PENDIENTE = "pendiente"
    EN_PROCESO = "en_proceso"
    COMPLETADA = "completada"
    CANCELADA = "cancelada"


class OrdenProduccion(Base):
    __tablename__ = "ordenes_produccion"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    idOrden = Column(String(100), unique=True, nullable=False, index=True)
    producto = Column(String(255), nullable=False)
    cantidad = Column(Integer, nullable=False)
    estado = Column(Enum(EstadoOrden), default=EstadoOrden.PENDIENTE, nullable=False)
    hoja_ruta = Column(Text, nullable=True)  # JSON con los pasos de fabricación
    archivo_tex = Column(String(500), nullable=True)  # Ruta del archivo .tex generado
    fecha_creacion = Column(DateTime, default=datetime.utcnow, nullable=False)
    fecha_actualizacion = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<OrdenProduccion(idOrden='{self.idOrden}', producto='{self.producto}', cantidad={self.cantidad})>"


def get_db():
    """Dependencia para obtener sesión de base de datos"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Inicializar base de datos creando todas las tablas"""
    Base.metadata.create_all(bind=engine)
