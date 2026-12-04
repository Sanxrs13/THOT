from flask import jsonify, request, session
from vistas import Vistas


def registrar_api(app, sistema, usuario_actual, requiere, lectura_catalogo, cuerpo, solo_admin_toca_admin):
    @app.get("/api/facultades")
    @lectura_catalogo
    def facultades_listar():
        return jsonify([Vistas.facultad(f) for f in sistema.facultades])

    @app.post("/api/facultades")
    @requiere("facultades", "gestionar")
    def facultades_crear():
        return jsonify(Vistas.facultad(sistema.crear_facultad(cuerpo()))), 201

    @app.put("/api/facultades/<codigo>")
    @requiere("facultades", "gestionar")
    def facultades_editar(codigo):
        return jsonify(Vistas.facultad(sistema.editar_facultad(codigo, cuerpo())))

    @app.delete("/api/facultades/<codigo>")
    @requiere("facultades", "gestionar")
    def facultades_eliminar(codigo):
        sistema.eliminar_facultad(codigo)
        return jsonify(ok=True)

    # --- carreras
    @app.get("/api/carreras")
    @lectura_catalogo
    def carreras_listar():
        return jsonify([Vistas.carrera(c) for c in sistema.carreras])

    @app.post("/api/carreras")
    @requiere("carreras", "gestionar")
    def carreras_crear():
        return jsonify(Vistas.carrera(sistema.crear_carrera(cuerpo()))), 201

    @app.put("/api/carreras/<codigo>")
    @requiere("carreras", "gestionar")
    def carreras_editar(codigo):
        return jsonify(Vistas.carrera(sistema.editar_carrera(codigo, cuerpo())))

    @app.delete("/api/carreras/<codigo>")
    @requiere("carreras", "gestionar")
    def carreras_eliminar(codigo):
        sistema.eliminar_carrera(codigo)
        return jsonify(ok=True)

    # --- usuarios
    @app.get("/api/usuarios")
    @requiere("usuarios")
    def usuarios_listar():
        return jsonify([Vistas.usuario(u) for u in sistema.usuarios])

    @app.get("/api/docentes")
    @requiere("horarios", "gestionar")
    def docentes_listar():
        return jsonify([Vistas.usuario(u) for u in sistema.usuarios if u.tipo == "Docente"])

    @app.post("/api/usuarios")
    @requiere("usuarios", "gestionar")
    def usuarios_crear():
        d = cuerpo()
        solo_admin_toca_admin(rol_nuevo=d.get("rol"))
        return jsonify(Vistas.usuario(sistema.crear_usuario(d))), 201

    @app.put("/api/usuarios/<cedula>")
    @requiere("usuarios", "gestionar")
    def usuarios_editar(cedula):
        d = cuerpo()
        solo_admin_toca_admin(rol_nuevo=d.get("rol"), cedula=cedula)
        u = sistema.editar_usuario(cedula, d)
        if session.get("cedula") == cedula:       # si se edita a si mismo, la sesion sigue al nuevo numero
            session["cedula"] = u.cedula
        return jsonify(Vistas.usuario(u))

    @app.delete("/api/usuarios/<cedula>")
    @requiere("usuarios", "gestionar")
    def usuarios_eliminar(cedula):
        if session.get("cedula") == cedula:
            raise ValueError("No puede eliminar su propio usuario")
        solo_admin_toca_admin(cedula=cedula)
        sistema.eliminar_usuario(cedula)
        return jsonify(ok=True)

    # --- materias
    @app.get("/api/materias")
    @lectura_catalogo
    def materias_listar():
        return jsonify([Vistas.materia(m) for m in sistema.materias])

    @app.post("/api/materias")
    @requiere("materias", "gestionar")
    def materias_crear():
        return jsonify(Vistas.materia(sistema.crear_materia(cuerpo()))), 201

    @app.put("/api/materias/<codigo>")
    @requiere("materias", "gestionar")
    def materias_editar(codigo):
        return jsonify(Vistas.materia(sistema.editar_materia(codigo, cuerpo())))

    @app.delete("/api/materias/<codigo>")
    @requiere("materias", "gestionar")
    def materias_eliminar(codigo):
        sistema.eliminar_materia(codigo)
        return jsonify(ok=True)

    # --- espacios
    @app.get("/api/espacios")
    @lectura_catalogo
    def espacios_listar():
        return jsonify([Vistas.espacio(e) for e in sistema.espacios])

    @app.post("/api/espacios")
    @requiere("espacios", "gestionar")
    def espacios_crear():
        return jsonify(Vistas.espacio(sistema.crear_espacio(cuerpo()))), 201

    @app.put("/api/espacios/<id>")
    @requiere("espacios", "gestionar")
    def espacios_editar(id):
        return jsonify(Vistas.espacio(sistema.editar_espacio(id, cuerpo())))

    @app.delete("/api/espacios/<id>")
    @requiere("espacios", "gestionar")
    def espacios_eliminar(id):
        sistema.eliminar_espacio(id)
        return jsonify(ok=True)

    # --- asignaciones (horarios)
    @app.get("/api/asignaciones")
    @requiere("horarios")
    def asignaciones_listar():
        a = request.args
        lista = sistema.listar_asignaciones(a.get("facultad", ""), a.get("carrera", ""), a.get("periodo", ""),
                                            a.get("semestre", ""), a.get("paralelo", ""))
        return jsonify([Vistas.asignacion(x) for x in lista])

    @app.get("/api/asignaciones/mias")
    @requiere("asignadas")
    def asignaciones_mias():
        """Docente: solo las suyas. Los demas roles con acceso ven todas."""
        u = usuario_actual()
        docente = u.cedula if u.tipo == "Docente" else ""
        lista = sistema.listar_asignaciones(docente=docente)
        return jsonify([Vistas.asignacion(x) for x in lista])

    @app.post("/api/asignaciones")
    @requiere("horarios", "gestionar")
    def asignaciones_crear():
        return jsonify(Vistas.asignacion(sistema.crear_asignacion(cuerpo()))), 201

    @app.post("/api/horarios/generar")
    @requiere("horarios", "gestionar")
    def horarios_generar():
        return jsonify(sistema.generar_horario(cuerpo())), 201

    @app.delete("/api/asignaciones/<id>")
    @requiere("horarios", "gestionar")
    def asignaciones_eliminar(id):
        sistema.eliminar_asignacion(id)
        return jsonify(ok=True)

