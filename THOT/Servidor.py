"""
http://127.0.0.1:5000
"""
import os
import secrets
import threading
import time
import webbrowser
from functools import wraps
from pathlib import Path

from flask import Flask, jsonify, redirect, request, send_from_directory, session

from composicion import FabricaSistema, crear_sistema
from Permisos import MODULOS, permisos_de, puede
from Sistema import NoEncontrado
from rutas_api import registrar_api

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


def crear_app(ruta_json=None):
    ruta_json = ruta_json or str(RAIZ / "datos.json")
    sistema = FabricaSistema.crear(ruta_json)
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
    intentos = {}           
    
    def usuario_actual():
        cedula = session.get("cedula")
        if not cedula:
            return None
        try:
            return sistema.usuario(cedula)
        except NoEncontrado:
            session.clear()
            return None

    def requiere(modulo, accion="ver"):
        def decorador(f):
            @wraps(f)
            def interno(*a, **kw):
                u = usuario_actual()
                if u is None:
                    return jsonify(error="Debe iniciar sesion"), 401
                if not puede(u.tipo, modulo, accion):
                    return jsonify(error="No tiene permiso para esta accion"), 403
                return f(*a, **kw)
            return interno
        return decorador

    def cuerpo():
        d = request.get_json(silent=True)
        if not isinstance(d, dict):
            raise ValueError("Peticion no valida")
        return d

    @app.errorhandler(ValueError)
    def _valor(e):
        return jsonify(error=str(e)), 400

    @app.errorhandler(PermissionError)
    def _prohibido(e):
        return jsonify(error=str(e)), 403

    def solo_admin_toca_admin(rol_nuevo=None, cedula=None):
        """Evita que un coordinador se de (o le de a otro) permisos de administrador."""
        if usuario_actual().tipo == "Administrador":
            return
        if rol_nuevo == "Administrador" or (cedula and sistema.usuario(cedula).tipo == "Administrador"):
            raise PermissionError("Solo un administrador puede crear, modificar o eliminar administradores")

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
            u = usuario_actual()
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

    def info_sesion(u):
        return {"cedula": u.cedula, "nombre": u.nombre, "correo": u.correo, "rol": u.tipo,
                "rolNombre": u.ETIQUETA, "nivel": u.nivel,
                "carreraCodigo": u.carrera.codigo if u.carrera else None,
                "facultadCodigo": u.facultad.codigo if u.facultad else None,
                "permisos": {m: sorted(a) for m, a in permisos_de(u.tipo).items()},
                "paginaInicial": "/Interfaz/" + PAGINA_DE_MODULO[
                    next(m for m in MODULOS if puede(u.tipo, m))]}

    @app.post("/api/login")
    def login():
        d = cuerpo()
        ident = str(d.get("usuario", "")).strip().lower()
        clave = str(d.get("contrasena", ""))
        fallos, hasta = intentos.get(ident, (0, 0))
        if hasta > time.time():
            return jsonify(error=f"Demasiados intentos. Espere {int(hasta - time.time()) + 1} segundos."), 429
        with sistema.cerrojo:
            u = sistema.autenticador.autenticar(sistema.usuarios, ident, clave)
        if u is None:
            fallos += 1
            intentos[ident] = (fallos, time.time() + 30 if fallos >= 5 else 0)
            if fallos >= 5:
                intentos[ident] = (0, time.time() + 30)
            return jsonify(error="Usuario o contrasena incorrectos"), 401
        if u.migrar_contrasena_legada(clave):
            sistema.guardar()
        intentos.pop(ident, None)
        session.clear()
        session["cedula"] = u.cedula
        return jsonify(info_sesion(u))

    @app.post("/api/logout")
    def logout():
        session.clear()
        return jsonify(ok=True)

    @app.get("/api/sesion")
    def sesion():
        u = usuario_actual()
        if u is None:
            return jsonify(error="Debe iniciar sesion"), 401
        return jsonify(info_sesion(u))

    def lectura_catalogo(f):
        @wraps(f)
        def interno(*a, **kw):
            u = usuario_actual()
            if u is None:
                return jsonify(error="Debe iniciar sesion"), 401
            if not permisos_de(u.tipo):
                return jsonify(error="No tiene permiso"), 403
            return f(*a, **kw)
        return interno

    # --- facultades
    registrar_api(app, sistema, usuario_actual, requiere, lectura_catalogo, cuerpo, solo_admin_toca_admin)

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
    app.run(host="0.0.0.0", port=puerto, debug=False, threaded=True)
    #127.0.0.1
