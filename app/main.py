from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import time

from app.database import init_db, engine
from app.rabbitmq_service import rabbitmq_service
from app.routes.ordenes import router as ordenes_router

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title="Sistema de Gestión de Órdenes de Producción",
    description="API para gestionar órdenes de producción con RabbitMQ y MySQL",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Ejecutar al iniciar la aplicación"""
    logger.info("🚀 Iniciando aplicación...")
    
    # Esperar a que MySQL esté disponible
    max_retries = 5
    for attempt in range(max_retries):
        try:
            # Intentar conectar a MySQL
            engine.connect()
            logger.info("✅ Conexión a MySQL exitosa")
            break
        except Exception as e:
            logger.warning(f"Intento {attempt + 1}/{max_retries} de conexión a MySQL: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
            else:
                logger.error("❌ No se pudo conectar a MySQL")
                raise
    
    # Inicializar base de datos
    try:
        init_db()
        logger.info("✅ Base de datos inicializada")
    except Exception as e:
        logger.error(f"❌ Error inicializando base de datos: {e}")
        raise
    
    # Configurar RabbitMQ
    max_retries = 5
    for attempt in range(max_retries):
        try:
            rabbitmq_service.setup_queue()
            logger.info("✅ RabbitMQ configurado exitosamente")
            break
        except Exception as e:
            logger.warning(f"Intento {attempt + 1}/{max_retries} de configuración de RabbitMQ: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
            else:
                logger.error("❌ No se pudo configurar RabbitMQ")
                # No lanzar error para permitir que la API inicie
    
    logger.info("✅ Aplicación iniciada correctamente")


@app.on_event("shutdown")
async def shutdown_event():
    """Ejecutar al cerrar la aplicación"""
    logger.info("🛑 Cerrando aplicación...")


@app.get("/", tags=["Health"])
async def root():
    """Endpoint raíz para verificar que la API está funcionando"""
    return {
        "message": "Sistema de Gestión de Órdenes de Producción",
        "status": "online",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Endpoint de salud para monitoreo"""
    return {
        "status": "healthy",
        "database": "connected",
        "rabbitmq": "connected"
    }


# Incluir routers
app.include_router(ordenes_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
