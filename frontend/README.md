# 🎨 Interfaz Gráfica de Gestión de Órdenes de Producción

## 🚀 Características

### ✨ Funcionalidades Principales

1. **Crear Órdenes de Producción**
   - Formulario intuitivo con validación
   - Campos: ID de Orden, Producto y Cantidad
   - Envío automático a RabbitMQ

2. **Visualizar Órdenes**
   - Tarjetas con diseño moderno
   - Estados con códigos de color:
     - 🟡 **PENDIENTE** - Amarillo
     - 🔵 **EN_PROCESO** - Azul
     - 🟢 **COMPLETADO** - Verde
     - 🔴 **CANCELADO** - Rojo

3. **Editar Órdenes**
   - Modal profesional de edición
   - Modificar producto, cantidad y estado
   - Actualización en tiempo real

4. **Eliminar Órdenes**
   - Confirmación antes de eliminar
   - Eliminación instantánea

5. **Buscar y Filtrar**
   - Búsqueda en tiempo real
   - Filtro por ID, producto o estado

6. **Auto-actualización**
   - Refresco automático cada 30 segundos
   - Botón de actualización manual

## 🎨 Diseño

### Paleta de Colores Profesional
- **Azul Primario**: `#1e3a8a` - Encabezados y elementos principales
- **Azul Secundario**: `#3b82f6` - Botones y acentos
- **Fondo Oscuro**: `#0f172a` - Fondo principal
- **Tarjetas**: `#1e293b` - Fondo de tarjetas
- **Bordes**: `#334155` - Separadores

### Efectos Visuales
- Animaciones suaves en hover
- Transiciones de 0.3s
- Sombras profesionales
- Diseño responsive

## 📱 Acceso

### URL Principal
```
http://localhost:8001/app
```

### Otras URLs Importantes
- **API Docs**: http://localhost:8001/docs
- **RabbitMQ**: http://localhost:15673
- **Health Check**: http://localhost:8001/health

## 🖥️ Uso

### 1. Crear una Nueva Orden

1. Completa el formulario en la parte superior:
   - **ID de Orden**: Ej. `ORD-2024-008`
   - **Producto**: Ej. `Tornillo M8x20`
   - **Cantidad**: Ej. `1000`
2. Haz clic en **➕ Crear Orden**
3. Verás una notificación de éxito
4. La orden aparecerá en la lista después de procesarse

### 2. Editar una Orden

1. En la tarjeta de la orden, haz clic en **✏️ Editar**
2. Modifica los campos deseados en el modal
3. Haz clic en **Guardar Cambios**
4. La orden se actualizará instantáneamente

### 3. Eliminar una Orden

1. En la tarjeta de la orden, haz clic en **🗑️ Eliminar**
2. Confirma la eliminación en el diálogo
3. La orden desaparecerá de la lista

### 4. Buscar Órdenes

1. Usa la barra de búsqueda superior
2. Escribe el ID, producto o estado
3. Los resultados se filtran en tiempo real

## 🔄 Flujo de Datos

```
Usuario → Interfaz Web → API FastAPI → RabbitMQ → Worker → MySQL
                                                              ↓
                                                     Genera .tex
```

## 📊 Información Mostrada

Cada tarjeta de orden muestra:
- 📦 ID de la orden
- 🏷️ Estado (con código de color)
- 📝 Producto
- 📊 Cantidad
- ✅ Indicador de archivo .tex generado
- 📅 Fecha de creación

## 💡 Características Técnicas

### Frontend
- HTML5 semántico
- CSS3 con variables personalizadas
- JavaScript ES6+ vanilla (sin frameworks)
- Diseño responsive con CSS Grid y Flexbox
- Fetch API para comunicación con backend

### Integración
- CORS habilitado para desarrollo
- Manejo de errores robusto
- Notificaciones toast para feedback
- Auto-refresh cada 30 segundos

### Accesibilidad
- Contraste de colores WCAG AA compliant
- Formularios con labels asociados
- Mensajes de error descriptivos
- Teclado-friendly

## 🎯 Estados de Orden

| Estado | Color | Descripción |
|--------|-------|-------------|
| PENDIENTE | 🟡 Amarillo | Orden creada, esperando proceso |
| EN_PROCESO | 🔵 Azul | Orden en fabricación |
| COMPLETADO | 🟢 Verde | Orden terminada |
| CANCELADO | 🔴 Rojo | Orden cancelada |

## 🔧 Troubleshooting

### La interfaz no carga
1. Verifica que la API esté corriendo: `docker ps`
2. Revisa los logs: `docker logs produccion_api`
3. Confirma la URL: http://localhost:8001/app

### No se muestran las órdenes
1. Verifica el estado de la API: http://localhost:8001/health
2. Revisa la consola del navegador (F12)
3. Confirma que MySQL esté corriendo

### No se crean órdenes
1. Verifica que RabbitMQ esté corriendo
2. Revisa los logs del worker: `docker logs produccion_worker`
3. Confirma que todos los campos estén completos

## 📸 Capturas

### Vista Principal
- Header azul con gradiente
- Formulario de creación
- Grid de tarjetas de órdenes

### Modal de Edición
- Diseño centrado con backdrop blur
- Formulario con validación
- Botones de acción

### Notificaciones
- Toast en esquina inferior derecha
- Colores según tipo (éxito/error/info)
- Auto-desaparece en 4 segundos

## 🎓 Implementación Técnica

### Arquitectura Frontend
```
frontend/
├── index.html    # Estructura HTML
├── styles.css    # Estilos profesionales
└── app.js        # Lógica de aplicación
```

### API Endpoints Usados
- `GET /api/v1/ordenes/` - Listar órdenes
- `POST /api/v1/ordenes/` - Crear orden
- `GET /api/v1/ordenes/{id}` - Obtener orden
- `PATCH /api/v1/ordenes/{id}` - Actualizar orden
- `DELETE /api/v1/ordenes/{id}` - Eliminar orden

## 🚀 Próximas Mejoras

- [ ] Gráficos de producción
- [ ] Exportar a PDF
- [ ] Filtros avanzados
- [ ] Modo oscuro/claro
- [ ] Historial de cambios
- [ ] Dashboard de estadísticas

---

**¡Disfruta gestionando tus órdenes de producción con estilo! 🎨✨**
