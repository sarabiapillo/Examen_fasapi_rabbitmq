from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db, OrdenProduccion, EstadoOrden
from app.schemas import (
    OrdenProduccionCreate,
    OrdenProduccionUpdate,
    OrdenProduccionResponse,
    MessageResponse
)
from app.rabbitmq_service import rabbitmq_service

router = APIRouter(prefix="/ordenes", tags=["Órdenes de Producción"])


@router.post("/", response_model=MessageResponse, status_code=status.HTTP_202_ACCEPTED)
async def crear_orden_produccion(
    orden: OrdenProduccionCreate,
    db: Session = Depends(get_db)
):
    """
    Crear una nueva orden de producción
    
    - **idOrden**: ID único de la orden
    - **producto**: Nombre del producto a fabricar
    - **cantidad**: Cantidad a producir (debe ser > 0)
    
    La orden se envía a RabbitMQ para procesamiento asíncrono.
    El worker la procesará e insertará en la base de datos.
    """
    # Verificar que no exista
    existing = db.query(OrdenProduccion).filter(
        OrdenProduccion.idOrden == orden.idOrden
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe una orden con idOrden '{orden.idOrden}'"
        )
    
    # Publicar mensaje en RabbitMQ
    success = rabbitmq_service.publish_message(
        action="CREATE",
        data={
            "idOrden": orden.idOrden,
            "producto": orden.producto,
            "cantidad": orden.cantidad
        }
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al enviar mensaje a RabbitMQ"
        )
    
    return MessageResponse(
        message="Orden enviada a RabbitMQ para procesamiento",
        data={
            "idOrden": orden.idOrden,
            "producto": orden.producto,
            "cantidad": orden.cantidad,
            "queue": rabbitmq_service.queue
        }
    )


@router.get("/", response_model=List[OrdenProduccionResponse])
async def listar_ordenes(
    skip: int = 0,
    limit: int = 100,
    estado: str = None,
    db: Session = Depends(get_db)
):
    """
    Obtener listado de órdenes de producción
    
    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a retornar
    - **estado**: Filtrar por estado (opcional): pendiente, en_proceso, completada, cancelada
    """
    query = db.query(OrdenProduccion)
    
    if estado:
        try:
            estado_enum = EstadoOrden(estado)
            query = query.filter(OrdenProduccion.estado == estado_enum)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estado inválido. Opciones: {[e.value for e in EstadoOrden]}"
            )
    
    ordenes = query.offset(skip).limit(limit).all()
    return ordenes


@router.get("/{idOrden}", response_model=OrdenProduccionResponse)
async def obtener_orden(
    idOrden: str,
    db: Session = Depends(get_db)
):
    """
    Obtener una orden de producción específica por su ID
    
    - **idOrden**: ID de la orden a buscar
    """
    orden = db.query(OrdenProduccion).filter(
        OrdenProduccion.idOrden == idOrden
    ).first()
    
    if not orden:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Orden '{idOrden}' no encontrada"
        )
    
    return orden


@router.patch("/{idOrden}", response_model=MessageResponse)
async def actualizar_orden(
    idOrden: str,
    orden_update: OrdenProduccionUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualizar una orden de producción existente
    
    - **idOrden**: ID de la orden a actualizar
    - **producto**: Nuevo nombre del producto (opcional)
    - **cantidad**: Nueva cantidad (opcional)
    - **estado**: Nuevo estado (opcional): pendiente, en_proceso, completada, cancelada
    
    La actualización se envía a RabbitMQ para procesamiento asíncrono.
    """
    # Verificar que exista
    orden = db.query(OrdenProduccion).filter(
        OrdenProduccion.idOrden == idOrden
    ).first()
    
    if not orden:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Orden '{idOrden}' no encontrada"
        )
    
    # Preparar datos de actualización
    update_data = {"idOrden": idOrden}
    
    if orden_update.producto is not None:
        update_data["producto"] = orden_update.producto
    if orden_update.cantidad is not None:
        update_data["cantidad"] = orden_update.cantidad
    if orden_update.estado is not None:
        update_data["estado"] = orden_update.estado.value
    
    # Publicar mensaje en RabbitMQ
    success = rabbitmq_service.publish_message(
        action="UPDATE",
        data=update_data
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al enviar mensaje a RabbitMQ"
        )
    
    return MessageResponse(
        message=f"Actualización de orden '{idOrden}' enviada a RabbitMQ para procesamiento",
        data=update_data
    )


@router.delete("/{idOrden}", response_model=MessageResponse)
async def eliminar_orden(
    idOrden: str,
    db: Session = Depends(get_db)
):
    """
    Eliminar (cancelar) una orden de producción
    
    - **idOrden**: ID de la orden a eliminar
    """
    orden = db.query(OrdenProduccion).filter(
        OrdenProduccion.idOrden == idOrden
    ).first()
    
    if not orden:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Orden '{idOrden}' no encontrada"
        )
    
    # Cambiar estado a cancelada en lugar de eliminar físicamente
    orden.estado = EstadoOrden.CANCELADA
    db.commit()
    
    return MessageResponse(
        message=f"Orden '{idOrden}' cancelada exitosamente",
        data={"idOrden": idOrden, "estado": "cancelada"}
    )
