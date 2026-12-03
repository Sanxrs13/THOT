"""[D] Raiz de composicion: el UNICO lugar donde se eligen las clases concretas y se conectan.

Servidor.py (web) y Main.py (consola) piden aqui el sistema ya armado. Para cambiar el
almacenamiento, el notificador o las reglas basta con tocar esta funcion.
"""
from Guardado import AlmacenJSON
from modelo import NotificadorConsola, ServicioAsignaciones, ServicioAutenticacion
from Sistema import Sistema


def crear_sistema(ruta_json, notificador=None, reglas=None):
    almacen = AlmacenJSON(ruta_json)                                                    
    servicio = ServicioAsignaciones(notificador or NotificadorConsola(), reglas)
    return Sistema(servicio, ServicioAutenticacion(), almacen, almacen)
