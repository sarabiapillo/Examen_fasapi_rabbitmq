# 🚀 INICIO RÁPIDO

## Pasos para ejecutar el proyecto:

### 1. Navegar a la carpeta del proyecto
```bash
cd produccion_api
```

### 2. Copiar variables de entorno (opcional)
```bash
copy .env.example .env
```

### 3. Iniciar con Docker Compose
```bash
docker-compose up --build
```

### 4. Esperar a que todos los servicios estén listos
- Verás logs de MySQL, RabbitMQ, API y Worker
- Espera mensajes como "✅ Aplicación iniciada correctamente"

### 5. Acceder a la documentación
- API Swagger: http://localhost:8000/docs
- RabbitMQ UI: http://localhost:15672 (admin/admin123)

### 6. Probar la API

#### Crear una orden:
```bash
curl -X POST "http://localhost:8000/api/v1/ordenes/" -H "Content-Type: application/json" -d "{\"idOrden\": \"ORD-001\", \"producto\": \"Tornillo M8\", \"cantidad\": 1000}"
```

#### Listar órdenes:
```bash
curl http://localhost:8000/api/v1/ordenes/
```

#### O usar el script de prueba:
```bash
pip install requests
python test_api.py
```

### 7. Ver archivos .tex generados
Los archivos LaTeX se generan en la carpeta `ordenes_tex/` dentro del contenedor.

Para verlos:
```bash
docker exec -it produccion_api ls -la /app/ordenes_tex/
```

Para copiar un archivo al host:
```bash
docker cp produccion_api:/app/ordenes_tex/ORD-001.tex .
```

## 🛑 Detener el proyecto
```bash
docker-compose down
```

## 🗑️ Limpiar todo (incluye base de datos)
```bash
docker-compose down -v
```

## 📊 Servicios disponibles:

| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| FastAPI | 8000 | API REST |
| MySQL | 3306 | Base de datos |
| RabbitMQ AMQP | 5672 | Cola de mensajes |
| RabbitMQ UI | 15672 | Panel de administración |

## 🔍 Ver logs:
```bash
# Todos los servicios
docker-compose logs -f

# Solo API
docker-compose logs -f api

# Solo Worker
docker-compose logs -f worker
```

## ✅ Flow completo:

1. Cliente envía POST a `/api/v1/ordenes/` ➡️
2. API valida y publica mensaje en RabbitMQ ➡️
3. Worker consume mensaje de la cola ➡️
4. Worker inserta datos en MySQL ➡️
5. Worker genera archivo .tex ➡️
6. Cliente consulta con GET la orden creada ✅

---
**¡Todo listo para producción!** 🎉
