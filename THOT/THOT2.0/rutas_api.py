"""Rutas /api/... de THOT, una Blueprint por modulo.

Cada ruta solo traduce HTTP -> llamada a Sistema -> JSON. Las URL y los JSON son los mismos
que antes, asi que las paginas HTML y thot-comun.js no necesitan cambios.
"""
from functools import wraps

from flask import Blueprint, jsonify, request, session

from limitador import LimitadorIntentos
from Permisos import permisos_de, puede
from repositorio import NoEncontrado
from vistas import vista


class ContextoWeb:
    """Reune lo que comparten todas las rutas: el sistema, la sesion actual y los permisos."""

    def __init__(self, sistema):
        self.sistema = sistema

    def usuario_actual(self):
        cedula = session.get("cedula")
        if not cedula:
            return None
        try:
            return self.sistema.usuario(cedula)
        except NoEncontrado:
            session.clear()
            return None

                                                                                   
    def requiere(self, modulo, accion="ver"):
        def decorador(f):
            @wraps(f)
            def interno(*a, **kw):
                u = self.usuario_actual()
                if u is None:
                    return jsonify(error="Debe iniciar sesion"), 401
                if not puede(u.tipo, modulo, accion):
                    return jsonify(error="No tiene permiso para esta accion"), 403
                return f(*a, **kw)
            return interno
        return decorador

                                                                                                     
                                                            
    def lectura_catalogo(self, f):
        @wraps(f)
        def interno(*a, **kw):
            u = self.usuario_actual()
            if u is None:
                return jsonify(error="Debe iniciar sesion"), 401
            if not permisos_de(u.tipo):
                return jsonify(error="No tiene permiso"), 403
            return f(*a, **kw)
        return interno

    @staticmethod
    def cuerpo():
        d = request.get_json(silent=True)
        if not isinstance(d, dict):
            raise ValueError("Peticion no valida")
        return d


                                                                                                 
                                             
def blueprint_crud(ctx, nombre, modulo, listar, crear, editar, eliminar):
    bp = Blueprint(nombre, __name__, url_prefix=f"/api/{nombre}")

    @bp.get("")
    @ctx.lectura_catalogo
    def listar_todos():
        return jsonify([vista(x) for x in listar()])

    @bp.post("")
    @ctx.requiere(modulo, "gestionar")
    def crear_uno():
        return jsonify(vista(crear(ctx.cuerpo()))), 201

    @bp.put("/<clave>")
    @ctx.requiere(modulo, "gestionar")
    def editar_uno(clave):
        return jsonify(vista(editar(clave, ctx.cuerpo())))

    @bp.delete("/<clave>")
    @ctx.requiere(modulo, "gestionar")
    def eliminar_uno(clave):
        eliminar(clave)
        return jsonify(ok=True)

    return bp


def blueprint_usuarios(ctx):
    s = ctx.sistema
    bp = Blueprint("usuarios", __name__, url_prefix="/api")

    @bp.get("/usuarios")
    @ctx.requiere("usuarios")
    def listar():
        return jsonify([vista(u) for u in s.usuarios])

    @bp.get("/docentes")
    @ctx.requiere("horarios", "gestionar")
    def docentes():
        return jsonify([vista(u) for u in s.docentes()])

    @bp.post("/usuarios")
    @ctx.requiere("usuarios", "gestionar")
    def crear():
        return jsonify(vista(s.crear_usuario(ctx.cuerpo()))), 201

    @bp.put("/usuarios/<cedula>")
    @ctx.requiere("usuarios", "gestionar")
    def editar(cedula):
        u = s.editar_usuario(cedula, ctx.cuerpo())
        if session.get("cedula") == cedula:                                                                
            session["cedula"] = u.cedula
        return jsonify(vista(u))

    @bp.delete("/usuarios/<cedula>")
    @ctx.requiere("usuarios", "gestionar")
    def eliminar(cedula):
        if session.get("cedula") == cedula:
            raise ValueError("No puede eliminar su propio usuario")
        s.eliminar_usuario(cedula)
        return jsonify(ok=True)

    return bp


def blueprint_asignaciones(ctx):
    s = ctx.sistema
    bp = Blueprint("asignaciones", __name__, url_prefix="/api/asignaciones")

    @bp.get("")
    @ctx.requiere("horarios")
    def listar():
        a = request.args
        lista = s.listar_asignaciones(a.get("facultad", ""), a.get("carrera", ""), a.get("periodo", ""),
                                      a.get("semestre", ""), a.get("paralelo", ""))
        return jsonify([vista(x) for x in lista])

    @bp.get("/mias")
    @ctx.requiere("asignadas")
    def mias():
        """Docente: solo las suyas. Los demas roles con acceso ven todas."""
        u = ctx.usuario_actual()
        docente = u.cedula if u.es_docente() else ""                                            
        return jsonify([vista(x) for x in s.listar_asignaciones(docente=docente)])

    @bp.post("")
    @ctx.requiere("horarios", "gestionar")
    def crear():
        return jsonify(vista(s.crear_asignacion(ctx.cuerpo()))), 201

    @bp.delete("/<id>")
    @ctx.requiere("horarios", "gestionar")
    def eliminar(id):
        s.eliminar_asignacion(id)
        return jsonify(ok=True)

    return bp


def blueprint_sesion(ctx, info_sesion, limitador=None):
    s = ctx.sistema
    limitador = limitador or LimitadorIntentos()
    bp = Blueprint("sesion", __name__, url_prefix="/api")

    @bp.post("/login")
    def login():
        d = ctx.cuerpo()
        ident = str(d.get("usuario", "")).strip().lower()
        clave = str(d.get("contrasena", ""))
        espera = limitador.segundos_restantes(ident)
        if espera:
            return jsonify(error=f"Demasiados intentos. Espere {espera} segundos."), 429
        with s.cerrojo:
            u = s.autenticador.autenticar(list(s.usuarios), ident, clave)
        if u is None:
            limitador.registrar_fallo(ident)
            return jsonify(error="Usuario o contrasena incorrectos"), 401
        limitador.limpiar(ident)
        session.clear()
        session["cedula"] = u.cedula
        return jsonify(info_sesion(u))

    @bp.post("/logout")
    def logout():
        session.clear()
        return jsonify(ok=True)

    @bp.get("/sesion")
    def sesion():
        u = ctx.usuario_actual()
        if u is None:
            return jsonify(error="Debe iniciar sesion"), 401
        return jsonify(info_sesion(u))

    return bp


def registrar_api(app, ctx, info_sesion, limitador=None):
    s = ctx.sistema
    for bp in (
        blueprint_sesion(ctx, info_sesion, limitador),
        blueprint_crud(ctx, "facultades", "facultades", lambda: s.facultades,
                       s.crear_facultad, s.editar_facultad, s.eliminar_facultad),
        blueprint_crud(ctx, "carreras", "carreras", lambda: s.carreras,
                       s.crear_carrera, s.editar_carrera, s.eliminar_carrera),
        blueprint_usuarios(ctx),
        blueprint_crud(ctx, "materias", "materias", lambda: s.materias,
                       s.crear_materia, s.editar_materia, s.eliminar_materia),
        blueprint_crud(ctx, "espacios", "espacios", lambda: s.espacios,
                       s.crear_espacio, s.editar_espacio, s.eliminar_espacio),
        blueprint_asignaciones(ctx),
    ):
        app.register_blueprint(bp)
