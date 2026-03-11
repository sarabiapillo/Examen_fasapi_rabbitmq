"""Implementación del repositorio de órdenes de producción"""
from typing import List, Optional
from sqlalchemy.orm import Session

from application.ports.repositories import OrdenProduccionRepository
from core.domain.entities import OrdenProduccionEntity, EstadoOrden
from infrastructure.database.models import OrdenProduccionModel, EstadoOrdenDB


class SQLAlchemyOrdenRepository(OrdenProduccionRepository):
    """Implementación del repositorio usando SQLAlchemy"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def _to_entity(self, model: OrdenProduccionModel) -> OrdenProduccionEntity:
        """Convertir modelo de DB a entidad de dominio"""
        return OrdenProduccionEntity(
            id=model.id,
            idOrden=model.idOrden,
            producto=model.producto,
            cantidad=model.cantidad,
            estado=EstadoOrden(model.estado.value),
            hoja_ruta=model.hoja_ruta,
            archivo_tex=model.archivo_tex,
            fecha_creacion=model.fecha_creacion,
            fecha_actualizacion=model.fecha_actualizacion
        )
    
    def _to_model(self, entity: OrdenProduccionEntity) -> OrdenProduccionModel:
        """Convertir entidad de dominio a modelo de DB"""
        return OrdenProduccionModel(
            id=entity.id,
            idOrden=entity.idOrden,
            producto=entity.producto,
            cantidad=entity.cantidad,
            estado=EstadoOrdenDB(entity.estado.value),
            hoja_ruta=entity.hoja_ruta,
            archivo_tex=entity.archivo_tex,
            fecha_creacion=entity.fecha_creacion,
            fecha_actualizacion=entity.fecha_actualizacion
        )
    
    async def save(self, orden: OrdenProduccionEntity) -> OrdenProduccionEntity:
        """Guardar una orden"""
        model = self._to_model(orden)
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return self._to_entity(model)
    
    async def find_by_id_orden(self, idOrden: str) -> Optional[OrdenProduccionEntity]:
        """Buscar por idOrden"""
        model = self.session.query(OrdenProduccionModel).filter(
            OrdenProduccionModel.idOrden == idOrden
        ).first()
        
        return self._to_entity(model) if model else None
    
    async def find_by_id(self, id: int) -> Optional[OrdenProduccionEntity]:
        """Buscar por ID de base de datos"""
        model = self.session.query(OrdenProduccionModel).filter(
            OrdenProduccionModel.id == id
        ).first()
        
        return self._to_entity(model) if model else None
    
    async def find_all(
        self,
        skip: int = 0,
        limit: int = 100,
        estado: Optional[EstadoOrden] = None
    ) -> List[OrdenProduccionEntity]:
        """Listar órdenes"""
        query = self.session.query(OrdenProduccionModel)
        
        if estado:
            query = query.filter(OrdenProduccionModel.estado == EstadoOrdenDB(estado.value))
        
        models = query.offset(skip).limit(limit).all()
        return [self._to_entity(model) for model in models]
    
    async def update(self, orden: OrdenProduccionEntity) -> OrdenProduccionEntity:
        """Actualizar orden"""
        model = self.session.query(OrdenProduccionModel).filter(
            OrdenProduccionModel.idOrden == orden.idOrden
        ).first()
        
        if model:
            model.producto = orden.producto
            model.cantidad = orden.cantidad
            model.estado = EstadoOrdenDB(orden.estado.value)
            model.hoja_ruta = orden.hoja_ruta
            model.archivo_tex = orden.archivo_tex
            model.fecha_actualizacion = orden.fecha_actualizacion
            
            self.session.commit()
            self.session.refresh(model)
            return self._to_entity(model)
        
        return None
    
    async def delete(self, idOrden: str) -> bool:
        """Eliminar orden"""
        model = self.session.query(OrdenProduccionModel).filter(
            OrdenProduccionModel.idOrden == idOrden
        ).first()
        
        if model:
            self.session.delete(model)
            self.session.commit()
            return True
        
        return False
