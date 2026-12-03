"""[D] Raiz de composicion: el UNICO lugar donde se eligen las clases concretas y se conectan.

Servidor.py (web) y Main.py (consola) piden aqui el sistema ya armado. Para cambiar el
almacenamiento, el notificador o las reglas basta con tocar esta funcion.
"""
import os
from dotenv import load_dotenv

from Guardado import AlmacenJSON
from modelo import NotificadorConsola, ServicioAsignaciones, ServicioAutenticacion
from Sistema import Sistema
from supabase_store import AlmacenSupabase

load_dotenv()


def crear_sistema(ruta_json, notificador=None, reglas=None):
    url_supabase = os.getenv("SUPABASE_URL")
    clave_supabase = os.getenv("SUPABASE_SECRET_KEY") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    if url_supabase or clave_supabase:
        if not url_supabase or not clave_supabase:
            raise RuntimeError("Configura SUPABASE_URL y SUPABASE_SECRET_KEY")
        almacen = AlmacenSupabase(url_supabase, clave_supabase)
    else:
        almacen = AlmacenJSON(ruta_json)
    servicio = ServicioAsignaciones(notificador or NotificadorConsola(), reglas)
    return Sistema(servicio, ServicioAutenticacion(), almacen, almacen)
