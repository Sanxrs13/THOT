"""Punto único de composición e inyección de dependencias de THOT."""

from Guardado import AlmacenJSON
from modelo import NotificadorConsola, ServicioAsignaciones, ServicioAutenticacion
from Sistema import Sistema


class FabricaSistema:
    @staticmethod
    def crear(ruta_json, notificador=None, reglas=None, almacen=None, autenticador=None):
        almacen = almacen or AlmacenJSON(ruta_json)
        servicio = ServicioAsignaciones(notificador or NotificadorConsola(), reglas)
        return Sistema(servicio, autenticador or ServicioAutenticacion(), almacen, almacen)


def crear_sistema(ruta_json, notificador=None, reglas=None):
    """Fachada compatible para scripts y versiones previas."""
    return FabricaSistema.crear(ruta_json, notificador, reglas)
