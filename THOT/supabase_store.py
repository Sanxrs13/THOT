import os

from Guardado import deserializar_datos, serializar_datos


class AlmacenSupabase:
    def __init__(self, url=None, clave=None, tabla=None):
        url = url or os.getenv("SUPABASE_URL")
        clave = clave or os.getenv("SUPABASE_SECRET_KEY") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
        self.tabla = tabla or os.getenv("SUPABASE_TABLE", "thot_state")
        if not url or not clave:
            raise RuntimeError("Configura SUPABASE_URL y SUPABASE_SECRET_KEY")
        try:
            from supabase import create_client
        except ImportError as e:
            raise RuntimeError("Instala las dependencias con: pip install -r requirements.txt") from e
        self.cliente = create_client(url, clave)

    def guardar(self, datos):
        self.cliente.table(self.tabla).upsert({"id": 1, "data": serializar_datos(datos)}).execute()

    def cargar(self):
        respuesta = self.cliente.table(self.tabla).select("data").eq("id", 1).execute()
        if not respuesta.data:
            return None
        return deserializar_datos(respuesta.data[0]["data"])

    def borrar(self):
        self.cliente.table(self.tabla).delete().eq("id", 1).execute()

    def version(self):
        respuesta = self.cliente.table(self.tabla).select("updated_at").eq("id", 1).execute()
        return respuesta.data[0].get("updated_at") if respuesta.data else None
