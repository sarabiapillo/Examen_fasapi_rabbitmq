// Configuración de la API
const API_BASE_URL = 'http://localhost:8001/api/v1';

// Estado de la aplicación
let ordenesData = [];
let editModalInstance = null;
let toastInstance = null;

// Inicialización
document.addEventListener('DOMContentLoaded', () => {
    cargarOrdenes();
    setupEventListeners();
    checkApiStatus();
    
    // Inicializar modal de Bootstrap
    const editModalEl = document.getElementById('editModal');
    editModalInstance = new bootstrap.Modal(editModalEl);
    
    // Inicializar toast de Bootstrap
    const toastEl = document.getElementById('toast');
    toastInstance = new bootstrap.Toast(toastEl, { autohide: true, delay: 4000 });
    
    // Auto-refresh cada 30 segundos
    setInterval(cargarOrdenes, 30000);
});

// Configurar Event Listeners
function setupEventListeners() {
    // Formulario de creación
    document.getElementById('ordenForm').addEventListener('submit', crearOrden);
    
    // Formulario de edición
    document.getElementById('editForm').addEventListener('submit', actualizarOrden);
    
    // Búsqueda en tiempo real
    document.getElementById('searchInput').addEventListener('input', filtrarOrdenes);
    
    // Cerrar modal al hacer clic fuera
    window.addEventListener('click', (event) => {
        const modal = document.getElementById('editModal');
        if (event.target === modal) {
            cerrarModal();
        }
    });
}

// Verificar estado de la API
async function checkApiStatus() {
    try {
        const response = await fetch(`${API_BASE_URL.replace('/api/v1', '')}/health`);
        const statusDot = document.getElementById('apiStatus');
        if (response.ok) {
            statusDot.style.background = '#10b981';
        } else {
            statusDot.style.background = '#ef4444';
        }
    } catch (error) {
        document.getElementById('apiStatus').style.background = '#ef4444';
    }
}

// Cargar todas las órdenes
async function cargarOrdenes() {
    try {
        const response = await fetch(`${API_BASE_URL}/ordenes/`);
        if (!response.ok) throw new Error('Error al cargar órdenes');
        
        const data = await response.json();
        ordenesData = data.data || [];
        renderOrdenes(ordenesData);
        actualizarContador();
    } catch (error) {
        console.error('Error:', error);
        mostrarToast('Error al cargar las órdenes', 'error');
        renderError();
    }
}

// Renderizar órdenes
function renderOrdenes(ordenes) {
    const container = document.getElementById('ordenesList');
    
    if (ordenes.length === 0) {
        container.innerHTML = `
            <div class="loading">
                <div class="spinner"></div>
                <p><i class="bi bi-inbox"></i> No hay órdenes de producción registradas</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = ordenes.map(orden => `
        <div class="orden-card" data-id="${orden.idOrden}">
            <div class="orden-header">
                <div class="orden-id"><i class="bi bi-box-seam-fill"></i> ${orden.idOrden}</div>
                <span class="orden-estado estado-${orden.estado}">
                    <i class="bi bi-flag-fill"></i> ${orden.estado}
                </span>
            </div>
            
            <div class="orden-details">
                <div class="orden-detail-item">
                    <span class="orden-detail-label"><i class="bi bi-box"></i> Producto:</span>
                    <span class="orden-detail-value">${orden.producto}</span>
                </div>
                <div class="orden-detail-item">
                    <span class="orden-detail-label"><i class="bi bi-list-ol"></i> Cantidad:</span>
                    <span class="orden-detail-value">${orden.cantidad.toLocaleString()} unidades</span>
                </div>
                ${orden.archivo_tex ? `
                <div class="orden-detail-item">
                    <span class="orden-detail-label"><i class="bi bi-file-earmark-text"></i> Documento:</span>
                    <span class="orden-detail-value"><i class="bi bi-check-circle-fill text-success"></i> .tex generado</span>
                </div>
                ` : ''}
            </div>
            
            <div class="orden-actions">
                <button class="btn btn-warning" onclick="abrirModalEdicion('${orden.idOrden}')">
                    <i class="bi bi-pencil-square"></i> Editar
                </button>
                <button class="btn btn-danger" onclick="confirmarEliminar('${orden.idOrden}')">
                    <i class="bi bi-trash3"></i> Eliminar
                </button>
            </div>
            
            <div class="orden-fecha">
                <i class="bi bi-calendar-check"></i> ${formatearFecha(orden.fecha_creacion)}
            </div>
        </div>
    `).join('');
}

// Renderizar error
function renderError() {
    const container = document.getElementById('ordenesList');
    container.innerHTML = `
        <div class="loading">
            <i class="bi bi-exclamation-triangle-fill" style="font-size: 3rem; color: #ef4444;"></i>
            <p style="color: #ef4444; margin-top: 20px;"><strong>Error al conectar con el servidor</strong></p>
            <p style="font-size: 0.9rem; margin-top: 10px;">Verifica que la API esté funcionando en http://localhost:8001</p>
        </div>
    `;
}

// Crear nueva orden
async function crearOrden(e) {
    e.preventDefault();
    
    const formData = {
        idOrden: document.getElementById('idOrden').value.trim(),
        producto: document.getElementById('producto').value.trim(),
        cantidad: parseInt(document.getElementById('cantidad').value)
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/ordenes/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Error al crear la orden');
        }
        
        const result = await response.json();
        mostrarToast('<i class="bi bi-check-circle-fill"></i> Orden creada exitosamente y enviada a RabbitMQ', 'success');
        
        // Limpiar formulario
        document.getElementById('ordenForm').reset();
        
        // Recargar órdenes
        setTimeout(cargarOrdenes, 1000); // Dar tiempo para que el worker procese
        
    } catch (error) {
        console.error('Error:', error);
        mostrarToast('❌ ' + error.message, 'error');
    }
}

// Abrir modal de edición
async function abrirModalEdicion(idOrden) {
    try {
        const response = await fetch(`${API_BASE_URL}/ordenes/${idOrden}`);
        if (!response.ok) throw new Error('Error al cargar la orden');
        
        const result = await response.json();
        const orden = result.data;
        
        // Llenar el formulario
        document.getElementById('editOrdenId').value = orden.idOrden;
        document.getElementById('editProducto').value = orden.producto;
        document.getElementById('editCantidad').value = orden.cantidad;
        document.getElementById('editEstado').value = orden.estado;
        
        // Mostrar modal
        editModalInstance.show();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarToast('<i class="bi bi-exclamation-triangle-fill"></i> Error al cargar los datos de la orden', 'danger');
    }
}

// Cerrar modal
function cerrarModal() {
    editModalInstance.hide();
}

// Actualizar orden
async function actualizarOrden(e) {
    e.preventDefault();
    
    const idOrden = document.getElementById('editOrdenId').value;
    const formData = {
        producto: document.getElementById('editProducto').value.trim(),
        cantidad: parseInt(document.getElementById('editCantidad').value),
        estado: document.getElementById('editEstado').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/ordenes/${idOrden}`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Error al actualizar la orden');
        }
        
        mostrarToast('<i class="bi bi-check-circle-fill"></i> Orden actualizada exitosamente', 'success');
        cerrarModal();
        
        // Recargar órdenes
        setTimeout(cargarOrdenes, 1000);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarToast('❌ ' + error.message, 'error');
    }
}

// Confirmar eliminación
function confirmarEliminar(idOrden) {
    if (confirm(`¿Estás seguro de eliminar la orden ${idOrden}?\n\nEsta acción no se puede deshacer.`)) {
        eliminarOrden(idOrden);
    }
}

// Eliminar orden
async function eliminarOrden(idOrden) {
    try {
        const response = await fetch(`${API_BASE_URL}/ordenes/${idOrden}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Error al eliminar la orden');
        }
        
        mostrarToast('<i class="bi bi-check-circle-fill"></i> Orden eliminada exitosamente', 'success');
        cargarOrdenes();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarToast('❌ ' + error.message, 'error');
    }
}

// Filtrar órdenes
function filtrarOrdenes() {
    const searchTerm = document.getElementById('searchInput').value.toLowerCase();
    
    const ordenesFiltradas = ordenesData.filter(orden => 
        orden.idOrden.toLowerCase().includes(searchTerm) ||
        orden.producto.toLowerCase().includes(searchTerm) ||
        orden.estado.toLowerCase().includes(searchTerm)
    );
    
    renderOrdenes(ordenesFiltradas);
    document.getElementById('totalOrdenes').textContent = 
        `${ordenesFiltradas.length} de ${ordenesData.length} órdenes`;
}

// Actualizar contador
function actualizarContador() {
    const total = ordenesData.length;
    document.getElementById('totalOrdenes').textContent = 
        `${total} ${total === 1 ? 'orden' : 'órdenes'}`;
}

// Mostrar toast notification
function mostrarToast(mensaje, tipo = 'info') {
    const toastEl = document.getElementById('toast');
    const toastBody = document.getElementById('toastBody');
    
    // Limpiar clases anteriores
    toastEl.classList.remove('bg-success', 'bg-danger', 'bg-info');
    
    // Agregar nueva clase según tipo
    if (tipo === 'success') {
        toastEl.classList.add('bg-success');
    } else if (tipo === 'danger') {
        toastEl.classList.add('bg-danger');
    } else {
        toastEl.classList.add('bg-info');
    }
    
    toastBody.innerHTML = mensaje;
    toastInstance.show();
}

// Formatear fecha
function formatearFecha(fechaString) {
    if (!fechaString) return 'N/A';
    
    const fecha = new Date(fechaString);
    const opciones = { 
        year: 'numeric', 
        month: '2-digit', 
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    };
    
    return fecha.toLocaleString('es-ES', opciones);
}

// Exportar funciones globales para onclick
window.abrirModalEdicion = abrirModalEdicion;
window.cerrarModal = cerrarModal;
window.confirmarEliminar = confirmarEliminar;
window.cargarOrdenes = cargarOrdenes;
