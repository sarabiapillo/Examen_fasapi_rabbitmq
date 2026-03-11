# Arquitectura del Sistema

## Diagrama de Flujo

```
┌─────────────────────────────────────────────────────────────────┐
│                     CLIENTE / USUARIO                            │
│                  (POST, GET, PATCH, DELETE)                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FastAPI (Puerto 8000)                      │
│  • Validación con Pydantic                                       │
│  • Endpoints REST (/api/v1/ordenes)                             │
│  • Documentación Swagger                                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Publica mensaje
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    RabbitMQ (Puertos 5672/15672)                │
│  • Exchange: ordenes_exchange (tipo: direct)                    │
│  • Queue: ordenes_produccion                                     │
│  • Routing Key: orden_produccion                                │
│  • Mensajes persistentes (durable)                              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Consume mensaje
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    WORKER (Consumer)                             │
│  • Consume mensajes de RabbitMQ                                 │
│  • Procesa acción (CREATE/UPDATE)                               │
│  • Genera hoja de ruta de fabricación                           │
│  • Inserta/Actualiza en MySQL                                   │
│  • Genera archivo .tex                                          │
└───────────────┬─────────────────────────────┬───────────────────┘
                │                             │
                │ INSERT/UPDATE               │ WRITE
                ▼                             ▼
┌──────────────────────────┐    ┌───────────────────────────────┐
│   MySQL (Puerto 3306)    │    │  FileSystem (/ordenes_tex/)   │
│  • Tabla: ordenes_prod   │    │  • Archivos .tex generados    │
│  • Datos persistentes    │    │  • Documentación de órdenes   │
│  • Estado de órdenes     │    │  • Formato LaTeX              │
└──────────────────────────┘    └───────────────────────────────┘
                ▲
                │
                │ SELECT (GET requests)
                │
┌─────────────────────────────────────────────────────────────────┐
│                       FastAPI (Lectura)                          │
│  • Consulta directa a MySQL para GET                            │
│  • Sin pasar por RabbitMQ                                       │
└─────────────────────────────────────────────────────────────────┘
```

## Flujo Detallado por Operación

### 1. POST - Crear Orden

```
Cliente → FastAPI → Validación → RabbitMQ (mensaje CREATE)
                                      ↓
                                  Worker consume
                                      ↓
                              ┌───────┴────────┐
                              ▼                ▼
                        Generar Hoja      Insertar
                        de Ruta           en MySQL
                              │                │
                              └───────┬────────┘
                                      ▼
                              Generar archivo .tex
                                      ▼
                            Actualizar ruta en MySQL
                                      ▼
                                  ✅ Completo
```

### 2. GET - Obtener Órdenes

```
Cliente → FastAPI → MySQL (SELECT) → Respuesta JSON
```

### 3. PATCH - Actualizar Orden

```
Cliente → FastAPI → Validación → RabbitMQ (mensaje UPDATE)
                                      ↓
                                  Worker consume
                                      ↓
                              ┌───────┴────────┐
                              ▼                ▼
                        Actualizar          Regenerar
                        MySQL              Hoja de Ruta
                              │                │
                              └───────┬────────┘
                                      ▼
                          Regenerar archivo .tex
                                      ▼
                                  ✅ Completo
```

### 4. DELETE - Cancelar Orden

```
Cliente → FastAPI → UPDATE estado='cancelada' en MySQL → Respuesta
```

## Componentes del Sistema

### 1. FastAPI (api)
- **Archivo**: `app/main.py`
- **Puerto**: 8000
- **Función**: Punto de entrada HTTP, validación, envío a RabbitMQ
- **Endpoints**: POST, GET, PATCH, DELETE
- **Health Check**: `/health`

### 2. RabbitMQ
- **Puertos**: 5672 (AMQP), 15672 (Management UI)
- **Exchange**: ordenes_exchange
- **Queue**: ordenes_produccion
- **Tipo**: Direct Exchange
- **Persistencia**: Mensajes yQueue durables

### 3. Worker (worker)
- **Archivo**: `app/workers/orden_consumer.py`
- **Función**: Consumir mensajes, procesar órdenes
- **Procesamiento**: Asíncrono
- **QoS**: 1 mensaje a la vez (prefetch_count=1)

### 4. MySQL
- **Puerto**: 3306
- **Base de datos**: produccion_db
- **Tabla principal**: ordenes_produccion
- **ORM**: SQLAlchemy

### 5. Generador de .tex
- **Archivo**: `app/tex_generator.py`
- **Función**: Crear documentos LaTeX de órdenes
- **Ubicación**: `/app/ordenes_tex/`
- **Formato**: LaTeX con información completa

## Ventajas de Esta Arquitectura

### ✅ Desacoplamiento
- API y procesamiento separados
- Cambios en uno no afectan al otro
- Fácil escalabilidad

### ✅ Asincronía
- Respuesta inmediata al cliente
- Procesamiento en background
- No bloquea la API

### ✅ Confiabilidad
- Mensajes persistentes
- Reintentos automáticos
- Logs detallados

### ✅ Escalabilidad
- Múltiples workers pueden consumir la misma cola
- Balanceo de carga automático por RabbitMQ
- Horizontal scaling fácil

### ✅ Trazabilidad
- Archivos .tex como documentación
- Logs en cada capa
- Estado persistido en BD

### ✅ Mantenibilidad
- Arquitectura limpia
- Separación de responsabilidades
- Código modular

## Tecnologías Clave

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| FastAPI | 0.109.0 | Framework Web |
| Pydantic | 2.5.3 | Validación de datos |
| SQLAlchemy | 2.0.25 | ORM |
| Pika | 1.3.2 | Cliente RabbitMQ |
| MySQL | 8.0 | Base de datos |
| RabbitMQ | 3.12 | Message Broker |
| Docker | - | Containerización |
| LaTeX | - | Generación de docs |

## Patrones de Diseño Utilizados

1. **Repository Pattern**: Abstracción de acceso a datos
2. **Producer-Consumer**: RabbitMQ para desacoplar
3. **Dependency Injection**: FastAPI Depends()
4. **Factory Pattern**: SessionLocal para BD
5. **Service Layer**: Lógica de negocio separada

---

**Sistema robusto, escalable y mantenible** 🚀
