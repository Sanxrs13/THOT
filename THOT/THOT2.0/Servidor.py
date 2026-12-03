"""
Servidor web de THOT.

Conecta las paginas HTML/CSS con el sistema en Python y guarda todo en datos.json.

    pip install flask
    python Servidor.py

Luego abrir  http://127.0.0.1:5000

Las rutas /api/... estan en rutas_api.py (una Blueprint por modulo).
"""
import os
import secrets
import threading
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, redirect, request, send_from_directory

from composicion import crear_sistema                                                                
from Permisos import MODULOS, permisos_de, puede
from repositorio import NoEncontrado
from rutas_api import ContextoWeb, registrar_api

RAIZ = Path(__file__).resolve().parent
PAGINA_INICIO = "THOT - PaginaInicio.html"
PAGINA_LOGIN = "THOT - IincioSesion.html"

                                                                      
PAGINAS = {
    "THOT - PaginaHorario.html": "horarios",
    "THOT - PaginaMateria.html": "materias",
    "THOT - PaginaUsuario.html": "usuarios",
    "THOT - PaginaCarrera.html": "carreras",
    "THOT - PaginaFacultad.html": "facultades",
    "THOT - PaginaEspacio.html": "espacios",
    "THOT - PaginaAsignadas.html": "asignadas",
}
PAGINA_DE_MODULO = {m: p for p, m in PAGINAS.items()}


def _clave_secreta():
    """La clave que firma las sesiones se crea una vez y se guarda en .clave_secreta."""
    ruta = RAIZ / ".clave_secreta"
    if not ruta.exists():
        ruta.write_text(secrets.token_hex(32))
    return ruta.read_text().strip()


def info_sesion(u):
    return {"cedula": u.cedula, "nombre": u.nombre, "correo": u.correo, "rol": u.tipo,
            "nivel": u.nivel, "carreraCodigo": u.carrera.codigo, "facultadCodigo": u.facultad.codigo,
            "permisos": {m: sorted(a) for m, a in permisos_de(u.tipo).items()},
            "paginaInicial": "/Interfaz/" + PAGINA_DE_MODULO[
                next(m for m in MODULOS if puede(u.tipo, m))]}


def crear_app(ruta_json=None, sistema=None, limitador=None):
    """[D] el sistema (y el limitador) pueden inyectarse; si no, se arman con la raiz de composicion."""
    if sistema is None:
        sistema = crear_sistema(ruta_json or str(RAIZ / "datos.json"))
        if not sistema.cargar():
            sistema.cargar_ejemplo()
            print("\n  Primer arranque: se creo datos.json con datos de ejemplo.")
            print("  Usuarios de prueba (contrasena: Thot2026):")
            for u in sistema.usuarios:
                print(f"    {u.tipo:<14} {u.correo}")
            print()

    app = Flask(__name__, static_folder=None)
    app.secret_key = _clave_secreta()
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      JSON_AS_ASCII=False)
    app.json.ensure_ascii = False
    app.sistema = sistema
    ctx = ContextoWeb(sistema)

    @app.errorhandler(ValueError)
    def _valor(e):
        return jsonify(error=str(e)), 400

    @app.errorhandler(NoEncontrado)
    def _noenc(e):
        return jsonify(error=str(e)), 404

    @app.after_request
    def _sin_cache(resp):
        if request.path.startswith("/api/") or request.path.startswith("/Interfaz/"):
            resp.headers["Cache-Control"] = "no-store"
        return resp

                                                                              
    @app.get("/")
    def raiz():
        return redirect("/Interfaz/" + PAGINA_INICIO)

    @app.get("/Interfaz/<path:nombre>")
    def pagina(nombre):
        modulo = PAGINAS.get(nombre)
        if modulo:
            u = ctx.usuario_actual()
            if u is None:
                return redirect("/Interfaz/" + PAGINA_LOGIN)
            if not puede(u.tipo, modulo):
                permitidas = [m for m in MODULOS if puede(u.tipo, m)]
                if not permitidas:
                    return redirect("/Interfaz/" + PAGINA_LOGIN)
                return redirect("/Interfaz/" + PAGINA_DE_MODULO[permitidas[0]])
        return send_from_directory(RAIZ / "Interfaz", nombre)

    @app.get("/Estilo/<path:nombre>")
    def estilo(nombre):
        return send_from_directory(RAIZ / "Estilo", nombre)

    @app.get("/Imagenes/<path:nombre>")
    def imagen(nombre):
        return send_from_directory(RAIZ / "Imagenes", nombre)

                                                                          
    registrar_api(app, ctx, info_sesion, limitador)

    @app.errorhandler(404)
    def _404(e):
        if request.path.startswith("/api/"):
            return jsonify(error="Ruta no encontrada"), 404
        return redirect("/Interfaz/" + PAGINA_INICIO)

    return app


if __name__ == "__main__":
    app = crear_app()
    puerto = int(os.environ.get("PORT", 5000))
    threading.Timer(1.0, lambda: webbrowser.open(f"http://127.0.0.1:{puerto}")).start()
    app.run(host="127.0.0.1", port=puerto, debug=False, threaded=True)
