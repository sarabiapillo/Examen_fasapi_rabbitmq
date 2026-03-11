"""Excepciones del dominio"""


class DomainException(Exception):
    """Excepción base del dominio"""
    pass


class OrdenNotFoundException(DomainException):
    """Excepción cuando no se encuentra una orden"""
    def __init__(self, idOrden: str):
        self.idOrden = idOrden
        super().__init__(f"Orden '{idOrden}' no encontrada")


class OrdenAlreadyExistsException(DomainException):
    """Excepción cuando ya existe una orden con el mismo ID"""
    def __init__(self, idOrden: str):
        self.idOrden = idOrden
        super().__init__(f"Ya existe una orden con ID '{idOrden}'")


class InvalidQuantityException(DomainException):
    """Excepción cuando la cantidad no es válida"""
    def __init__(self, cantidad: int):
        self.cantidad = cantidad
        super().__init__(f"Cantidad inválida: {cantidad}. Debe ser mayor a 0")


class InvalidStateTransitionException(DomainException):
    """Excepción cuando la transición de estado no es válida"""
    def __init__(self, from_state: str, to_state: str):
        self.from_state = from_state
        self.to_state = to_state
        super().__init__(f"Transición de estado inválida: {from_state} -> {to_state}")
