"""Endpoints de órdenes de producción"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from infrastructure.api.v1.schemas import (
    OrdenProduccionCreate,
    OrdenProduccionUpdate,
    OrdenProduccionResponse,
    MessageResponse,
    EstadoOrdenEnum
)
from infrastructure.api.v1.dependencies import get_database, get_orden_service
from application.services import OrdenProduccionService
from core.domain.entities import EstadoOrden
from core.domain.exceptions import (
    OrdenNotFoundException,
    OrdenAlreadyExistsException,
    DomainException
)

router = APIRouter(prefix="/ordenes", tags=["Órdenes de Producción"])


@router.post("/", response_model=MessageResponse, status_code=status.HTTP_202_ACCEPTED)
async def crear_orden(
    orden: OrdenProduccionCreate,
    db: Session = Depends(get_database)
):
    """Crear nueva orden de producción"""
    try:
        service = get_orden_service(db)
        result = await service.crear_orden(
            idOrden=orden.idOrden,
            producto=orden.producto,
            cantidad=orden.cantidad
        )
        return MessageResponse(**result)
    except OrdenAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno: {str(e)}"
        )


@router.get("/", response_model=List[OrdenProduccionResponse])
async def listar_ordenes(
    skip: int = 0,
    limit: int = 100,
    estado: str = None,
    db: Session = Depends(get_database)
):
    """Listar órdenes de producción"""
    try:
        service = get_orden_service(db)
        estado_enum = None
        if estado:
            try:
                estado_enum = EstadoOrden(estado)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Estado inválido: {estado}"
                )
        
        ordenes = await service.listar_ordenes(skip=skip, limit=limit, estado=estado_enum)
        
        # Convertir entidades a schemas
        return [
            OrdenProduccionResponse(
                id=o.id,
                idOrden=o.idOrden,
                producto=o.producto,
                cantidad=o.cantidad,
                estado=EstadoOrdenEnum(o.estado.value),
                hoja_ruta=o.hoja_ruta,
                archivo_tex=o.archivo_tex,
                fecha_creacion=o.fecha_creacion,
                fecha_actualizacion=o.fecha_actualizacion
            )
            for o in ordenes
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno: {str(e)}"
        )


@router.get("/{idOrden}", response_model=OrdenProduccionResponse)
async def obtener_orden(
    idOrden: str,
    db: Session = Depends(get_database)
):
    """Obtener orden específica"""
    try:
        service = get_orden_service(db)
        orden = await service.obtener_orden(idOrden)
        
        return OrdenProduccionResponse(
            id=orden.id,
            idOrden=orden.idOrden,
            producto=orden.producto,
            cantidad=orden.cantidad,
            estado=EstadoOrdenEnum(orden.estado.value),
            hoja_ruta=orden.hoja_ruta,
            archivo_tex=orden.archivo_tex,
            fecha_creacion=orden.fecha_creacion,
            fecha_actualizacion=orden.fecha_actualizacion
        )
    except OrdenNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno: {str(e)}"
        )


@router.patch("/{idOrden}", response_model=MessageResponse)
async def actualizar_orden(
    idOrden: str,
    orden_update: OrdenProduccionUpdate,
    db: Session = Depends(get_database)
):
    """Actualizar orden de producción"""
    try:
        service = get_orden_service(db)
        
        estado_enum = None
        if orden_update.estado:
            estado_enum = EstadoOrden(orden_update.estado.value)
        
        result = await service.actualizar_orden(
            idOrden=idOrden,
            producto=orden_update.producto,
            cantidad=orden_update.cantidad,
            estado=estado_enum
        )
        
        return MessageResponse(**result)
    except OrdenNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno: {str(e)}"
        )


@router.delete("/{idOrden}", response_model=MessageResponse)
async def cancelar_orden(
    idOrden: str,
    db: Session = Depends(get_database)
):
    """Cancelar orden de producción"""
    try:
        service = get_orden_service(db)
        result = await service.actualizar_orden(
            idOrden=idOrden,
            estado=EstadoOrden.CANCELADA
        )
        return MessageResponse(
            message=f"Orden '{idOrden}' cancelada",
            data={"idOrden": idOrden}
        )
    except OrdenNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno: {str(e)}"
        )
