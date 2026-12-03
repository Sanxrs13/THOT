import os
from pathlib import Path

from dotenv import load_dotenv

from Guardado import AlmacenJSON
from supabase_store import AlmacenSupabase


def main():
    raiz = Path(__file__).resolve().parent
    load_dotenv(raiz / ".env")
    almacen_local = AlmacenJSON(str(raiz / "datos.json"))
    datos = almacen_local.cargar()
    if datos is None:
        raise SystemExit("No se encontro datos.json para migrar")
    almacen_remoto = AlmacenSupabase()
    almacen_remoto.guardar(datos)
    print("Datos migrados a Supabase.")


if __name__ == "__main__":
    main()
