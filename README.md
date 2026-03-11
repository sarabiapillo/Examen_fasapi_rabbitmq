# Sistema de Gestión de Órdenes de Producción

Sistema completo de gestión de órdenes de producción construido con **FastAPI**, **RabbitMQ** y **MySQL** siguiendo **Arquitectura Hexagonal** (Puertos y Adaptadores).

## 🏗️ Arquitectura Hexagonal

Este proyecto implementa Clean Architecture con tres capas principales:

### 📦 Estructura del Proyecto

```
produccion_api/
├── core/                           # 🎯 DOMINIO (núcleo del negocio)
│   ├── config/                     # Configuración
│   │   └── settings.py
│   ├── domain/                     # Entidades y reglas de negocio
│   │   ├── entities/
│   │   │   └── orden_produccion.py  # Entidad OrdenProduccion
│   │   ├── value_objects/
│   │   └── exceptions.py           # Excepciones del dominio
│   └── use_cases/                  # Casos de uso (lógica de negocio)
│       ├── create_orden.py
│       ├── get_orden.py
│       ├── update_orden.py
│       └── list_ordenes.py
│
├── application/                    # 🔌 APLICACIÓN (puertos)
│   ├── ports/                      # Interfaces/Abstracciones
│   │   ├── repositories.py         # Contrato del repositorio
│   │   └── services.py             # Contratos de servicios
│   └── services/                   # Servicios de aplicación
│       └── orden_service.py        # Orquestador de casos de uso
│
├── infrastructure/                 # 🔧 INFRAESTRUCTURA (adaptadores)
│   ├── api/                        # API REST
│   │   ├── main.py                 # FastAPI app
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   └── ordenes.py      # Endpoints REST
│   │       ├── dependencies/
│   │       │   └── database.py     # Inyección de dependencias
│   │       └── schemas.py          # Pydantic schemas
│   ├── adapters/                   # Implementaciones concretas
│   │   ├── database/
│   │   │   └── orden_repository.py # Implementación con SQLAlchemy
│   │   ├── messaging/
│   │   │   └── rabbitmq_broker.py  # Implementación RabbitMQ
│   │   └── documents/
│   │       └── latex_generator.py  # Generador de .tex
│   └── database/                   # Configuración DB
│       ├── models.py               # Modelos SQLAlchemy
│       └── session.py
│
├── app/                            # Workers y scripts
│   └── workers/
│       └── orden_consumer.py       # Worker consumidor RabbitMQ
├── ordenes_tex/                    # Archivos .tex generados  
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## 🚀 Características

- ✅ **API RESTful** con FastAPI
- ✅ **Mensajería asíncrona** con RabbitMQ
- ✅ **Base de datos** MySQL
- ✅ **Generación automática** de archivos LaTeX (.tex) por cada orden
- ✅ **Arquitectura limpia** y escalable
- ✅ **Dockerizado** completamente
- ✅ **Documentación automática** con Swagger/OpenAPI

## 📋 Funcionalidades

### Endpoints disponibles:

- **POST** `/api/v1/ordenes/` - Crear nueva orden de producción
- **GET** `/api/v1/ordenes/` - Listar todas las órdenes
- **GET** `/api/v1/ordenes/{idOrden}` - Obtener órden específica
- **PATCH** `/api/v1/ordenes/{idOrden}` - Actualizar órden
- **DELETE** `/api/v1/ordenes/{idOrden}` - Cancelar órden

### Flujo de trabajo:

1. **Cliente** realiza petición HTTP (POST/GET/PATCH)
2. **FastAPI** valida los datos y publica mensaje en **RabbitMQ**
3. **Worker** consume el mensaje de la cola
4. **Worker** genera hoja de ruta de fabricación
5. **Worker** inserta/actualiza datos en **MySQL**
6. **Worker** genera archivo **.tex** con la orden

## 🛠️ Tecnologías

- **FastAPI** - Framework web moderno y rápido
- **RabbitMQ** - Broker de mensajes AMQP
- **MySQL 8.0** - Base de datos relacional
- **SQLAlchemy** - ORM para Python
- **Pika** - Cliente de RabbitMQ
- **Pydantic** - Validación de datos
- **Docker** - Containerización
- **LaTeX** - Generación de documentos PDF

## 📦 Instalación y Ejecución

### Prerrequisitos

- Docker Desktop instalado
- Docker Compose

### Paso 1: Clonar/Descargar el proyecto

```bash
cd produccion_api
```

### Paso 2: Crear archivo .env

```bash
cp .env.example .env
```

(Opcional) Editar `.env` con tus configuraciones personalizadas.

### Paso 3: Construir y ejecutar con Docker Compose

```bash
docker-compose up --build
```

Esto iniciará:
- **MySQL** en puerto `3306`
- **RabbitMQ** en puerto `5672` (AMQP) y `15672` (UI)
- **API FastAPI** en puerto `8000`
- **Worker** consumidor de mensajes

### Paso 4: Acceder a la documentación

Una vez iniciado, accede a:

- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Redoc**: http://localhost:8000/redoc
- **RabbitMQ Management**: http://localhost:15672 (user: admin, pass: admin123)

## 📝 Ejemplos de Uso

### Crear una orden de producción

```bash
curl -X POST "http://localhost:8000/api/v1/ordenes/" \
  -H "Content-Type: application/json" \
  -d '{
    "idOrden": "ORD-2024-001",
    "producto": "Tornillo M8x20",
    "cantidad": 1000
  }'
```

### Listar órdenes

```bash
curl -X GET "http://localhost:8000/api/v1/ordenes/"
```

### Obtener orden específica

```bash
curl -X GET "http://localhost:8000/api/v1/ordenes/ORD-2024-001"
```

### Actualizar orden

```bash
curl -X PATCH "http://localhost:8000/api/v1/ordenes/ORD-2024-001" \
  -H "Content-Type: application/json" \
  -d '{
    "cantidad": 1500,
    "estado": "en_proceso"
  }'
```

### Cancelar orden

```bash
curl -X DELETE "http://localhost:8000/api/v1/ordenes/ORD-2024-001"
```

## 📂 Estructura del Proyecto

```
produccion_api/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Aplicación FastAPI principal
│   ├── config.py                  # Configuración
│   ├── database.py                # Modelos y sesión de BD
│   ├── schemas.py                 # Esquemas Pydantic
│   ├── rabbitmq_service.py        # Servicio de RabbitMQ
│   ├── tex_generator.py           # Generador de archivos .tex
│   ├── routes/
│   │   └── ordenes.py            # Endpoints de órdenes
│   └── workers/
│       └── orden_consumer.py      # Worker consumidor
├── ordenes_tex/                   # Archivos .tex generados
├── docker-compose.yml             # Orquestación de servicios
├── Dockerfile                     # Imagen de la aplicación
├── requirements.txt               # Dependencias Python
├── .env.example                   # Ejemplo de variables de entorno
└── README.md                      # Este archivo
```

## 🗄️ Esquema de Base de Datos

### Tabla: ordenes_produccion

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INT | ID autoincremental (PK) |
| idOrden | VARCHAR(100) | ID único de la orden |
| producto | VARCHAR(255) | Nombre del producto |
| cantidad | INT | Cantidad a producir |
| estado | ENUM | pendiente, en_proceso, completada, cancelada |
| hoja_ruta | TEXT | JSON con pasos de fabricación |
| archivo_tex | VARCHAR(500) | Ruta del archivo .tex |
| fecha_creacion | DATETIME | Fecha de creación |
| fecha_actualizacion | DATETIME | Fecha de última actualización |

## 🔧 Comandos Útiles

### Ver logs de un servicio específico

```bash
docker-compose logs -f api      # Logs de la API
docker-compose logs -f worker   # Logs del worker
docker-compose logs -f rabbitmq # Logs de RabbitMQ
docker-compose logs -f mysql    # Logs de MySQL
```

### Detener servicios

```bash
docker-compose down
```

### Detener y eliminar volúmenes (resetear BD)

```bash
docker-compose down -v
```

### Ejecutar solo la base de datos

```bash
docker-compose up mysql
```

### Acceder al contenedor de la API

```bash
docker exec -it produccion_api bash
```

### Ver archivos .tex generados

```bash
docker exec -it produccion_api ls -la /app/ordenes_tex
```

## 📊 Estados de Orden

- **pendiente**: Orden creada, esperando procesamiento
- **en_proceso**: Orden en fabricación
- **completada**: Orden finalizada exitosamente
- **cancelada**: Orden cancelada

## 🧪 Testing

Puedes usar el script de prueba incluido:

```bash
python test_api.py
```

O usar Postman/Insomnia importando la documentación desde `/docs`.

## 📄 Archivos .tex Generados

Cada orden de producción genera automáticamente un archivo LaTeX con:

- Información de la orden (ID, producto, cantidad)
- Hoja de ruta de fabricación
- Pasos del proceso
- Materiales requeridos
- Secciones para firmas de autorización

Los archivos se encuentran en: `ordenes_tex/`

Para compilar un .tex a PDF:

```bash
pdflatex ordenes_tex/ORD-2024-001.tex
```

## 🐛 Troubleshooting

### Error de conexión a MySQL

Espera unos segundos más, MySQL tarda en inicializarse. Verifica con:

```bash
docker-compose logs mysql
```

### Error de conexión a RabbitMQ

Verifica que RabbitMQ esté saludable:

```bash
docker-compose ps
```

### Los mensajes no se procesan

Verifica los logs del worker:

```bash
docker-compose logs -f worker
```

## 👨‍💻 Desarrollo

Para desarrollo local sin Docker:

1. Instalar dependencias:
```bash
pip install -r requirements.txt
```

2. Configurar variables de entorno en `.env`

3. Ejecutar servicios externos (MySQL, RabbitMQ)

4. Ejecutar API:
```bash
uvicorn app.main:app --reload
```

5. Ejecutar worker:
```bash
python -m app.workers.orden_consumer
```

## 📜 Licencia

MIT License

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor abre un issue o pull request.

---

**Desarrollado con ❤️ usando FastAPI + RabbitMQ + MySQL**
