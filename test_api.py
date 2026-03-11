import requests
import json
import time

# Configuración
BASE_URL = "http://localhost:8000/api/v1"

def print_separator():
    print("\n" + "="*70 + "\n")

def test_health():
    """Test de salud del servicio"""
    print("🔍 Probando endpoint de salud...")
    response = requests.get("http://localhost:8000/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print_separator()

def test_crear_orden():
    """Test de creación de orden"""
    print("📝 Creando orden de producción...")
    
    orden = {
        "idOrden": "ORD-2026-001",
        "producto": "Tornillo M8x20 Acero Inoxidable",
        "cantidad": 1000
    }
    
    response = requests.post(f"{BASE_URL}/ordenes/", json=orden)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print_separator()
    
    # Esperar a que el worker procese el mensaje
    print("⏳ Esperando 5 segundos para que el worker procese...")
    time.sleep(5)

def test_listar_ordenes():
    """Test de listado de órdenes"""
    print("📋 Listando todas las órdenes...")
    
    response = requests.get(f"{BASE_URL}/ordenes/")
    print(f"Status: {response.status_code}")
    ordenes = response.json()
    print(f"Total de órdenes: {len(ordenes)}")
    
    for orden in ordenes:
        print(f"\n  - {orden['idOrden']}: {orden['producto']} (x{orden['cantidad']}) - {orden['estado']}")
    
    print_separator()

def test_obtener_orden(idOrden):
    """Test de obtención de orden específica"""
    print(f"🔎 Obteniendo orden {idOrden}...")
    
    response = requests.get(f"{BASE_URL}/ordenes/{idOrden}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        orden = response.json()
        print(f"\nDetalles de la orden:")
        print(f"  ID: {orden['idOrden']}")
        print(f"  Producto: {orden['producto']}")
        print(f"  Cantidad: {orden['cantidad']}")
        print(f"  Estado: {orden['estado']}")
        print(f"  Archivo .tex: {orden['archivo_tex']}")
        print(f"  Fecha creación: {orden['fecha_creacion']}")
    else:
        print(f"Error: {response.json()}")
    
    print_separator()

def test_actualizar_orden(idOrden):
    """Test de actualización de orden"""
    print(f"✏️ Actualizando orden {idOrden}...")
    
    update = {
        "cantidad": 1500,
        "estado": "en_proceso"
    }
    
    response = requests.patch(f"{BASE_URL}/ordenes/{idOrden}", json=update)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print_separator()
    
    # Esperar a que el worker procese
    print("⏳ Esperando 5 segundos para que el worker procese...")
    time.sleep(5)

def test_cancelar_orden(idOrden):
    """Test de cancelación de orden"""
    print(f"❌ Cancelando orden {idOrden}...")
    
    response = requests.delete(f"{BASE_URL}/ordenes/{idOrden}")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print_separator()

def test_crear_multiples_ordenes():
    """Crear varias órdenes de ejemplo"""
    print("📦 Creando múltiples órdenes...")
    
    ordenes = [
        {"idOrden": "ORD-2026-002", "producto": "Tuerca M8 Hexagonal", "cantidad": 2000},
        {"idOrden": "ORD-2026-003", "producto": "Arandela M8 Plana", "cantidad": 3000},
        {"idOrden": "ORD-2026-004", "producto": "Perno M10x30", "cantidad": 500},
    ]
    
    for orden in ordenes:
        response = requests.post(f"{BASE_URL}/ordenes/", json=orden)
        print(f"  ✅ {orden['idOrden']}: {response.status_code}")
        time.sleep(1)
    
    print("\n⏳ Esperando 8 segundos para que el worker procese todas...")
    time.sleep(8)
    print_separator()

def test_filtrar_por_estado():
    """Test de filtrado por estado"""
    print("🔍 Filtrando órdenes por estado 'pendiente'...")
    
    response = requests.get(f"{BASE_URL}/ordenes/?estado=pendiente")
    print(f"Status: {response.status_code}")
    ordenes = response.json()
    print(f"Órdenes pendientes: {len(ordenes)}")
    
    for orden in ordenes:
        print(f"  - {orden['idOrden']}: {orden['producto']}")
    
    print_separator()

def main():
    """Ejecutar todos los tests"""
    print("\n" + "="*70)
    print("  🧪 TEST DEL SISTEMA DE ÓRDENES DE PRODUCCIÓN")
    print("="*70)
    
    try:
        # Test de salud
        test_health()
        
        # Crear primera orden
        test_crear_orden()
        
        # Obtener orden específica
        test_obtener_orden("ORD-2026-001")
        
        # Actualizar orden
        test_actualizar_orden("ORD-2026-001")
        
        # Verificar actualización
        test_obtener_orden("ORD-2026-001")
        
        # Crear múltiples órdenes
        test_crear_multiples_ordenes()
        
        # Listar todas
        test_listar_ordenes()
        
        # Filtrar por estado
        test_filtrar_por_estado()
        
        # Cancelar una orden
        test_cancelar_orden("ORD-2026-001")
        
        # Verificar cancelación
        test_obtener_orden("ORD-2026-001")
        
        print("\n✅ TODOS LOS TESTS COMPLETADOS EXITOSAMENTE")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("="*70 + "\n")

if __name__ == "__main__":
    main()
