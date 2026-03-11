"""Aplicación FastAPI principal"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import logging
import time
import os

from infrastructure.database import init_db
from infrastructure.database.models import engine
from infrastructure.adapters.messaging import RabbitMQMessageBroker
from infrastructure.api.v1.endpoints import ordenes_router

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación
app = FastAPI(
    title="Sistema de Gestión de Órdenes de Producción",
    description="API con Arquitectura Hexagonal",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Inicializar aplicación"""
    logger.info("🚀 Iniciando aplicación...")
    
    # Conectar a MySQL
    max_retries = 5
    for attempt in range(max_retries):
        try:
            engine.connect()
            logger.info("✅ MySQL conectado")
            break
        except Exception as e:
            logger.warning(f"Intento {attempt + 1}/{max_retries}: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
            else:
                logger.error("❌ No se pudo conectar a MySQL")
                raise
    
    # Inicializar BD
    try:
        init_db()
        logger.info("✅ Base de datos inicializada")
    except Exception as e:
        logger.error(f"❌ Error inicializando BD: {e}")
        raise
    
    # Configurar RabbitMQ
    for attempt in range(max_retries):
        try:
            broker = RabbitMQMessageBroker()
            await broker.setup()
            logger.info("✅ RabbitMQ configurado")
            break
        except Exception as e:
            logger.warning(f"Intento {attempt + 1}/{max_retries}: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
    
    logger.info("✅ Aplicación iniciada")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("🛑 Cerrando aplicación...")


@app.get("/", tags=["Health"])
async def root():
    return {
        "message": "Sistema de Gestión de Órdenes - Arquitectura Hexagonal",
        "status": "online",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}


# Incluir routers
app.include_router(ordenes_router, prefix="/api/v1")

# Servir archivos estáticos del frontend
frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")
    
    @app.get("/app", tags=["Frontend"])
    async def serve_frontend():
        """Servir la interfaz web"""
        return FileResponse(os.path.join(frontend_path, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("infrastructure.api.main:app", host="0.0.0.0", port=8000, reload=True)
