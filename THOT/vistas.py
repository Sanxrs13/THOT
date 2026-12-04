class Vistas:
    @staticmethod
    def facultad(f):
        return {"nombre": f.nombre, "codigo": f.codigo}

    @staticmethod
    def carrera(c):
        return {"nombre": c.nombre, "codigo": c.codigo, "edificio": c.edificio,
                "facultadCodigo": c.facultad.codigo, "facultadNombre": c.facultad.nombre}

    @staticmethod
    def usuario(u):
        return {"nombre": u.nombre, "cedula": u.cedula, "correo": u.correo, "nivel": u.nivel,
                "rol": u.tipo, "rolNombre": u.ETIQUETA,
                "facultadCodigo": u.facultad.codigo if u.facultad else None,
                "facultadNombre": u.facultad.nombre if u.facultad else None,
                "carreraCodigo": u.carrera.codigo if u.carrera else None,
                "carreraNombre": u.carrera.nombre if u.carrera else None}

    @staticmethod
    def materia(m):
        return {"nombre": m.nombre, "codigo": m.codigo, "creditos": m.creditos, "usarLab": m.usar_lab,
                "nivel": m.nivel, "horasSemana": m.horas_semana,
                "facultadCodigo": m.carrera.facultad.codigo, "facultadNombre": m.carrera.facultad.nombre,
                "carreraCodigo": m.carrera.codigo, "carreraNombre": m.carrera.nombre}

    @staticmethod
    def espacio(e):
        return {"id": e.id, "tipo": e.tipo, "codigoEdificio": e.codigo_edificio,
                "capacidad": e.capacidad, "codigoAula": e.codigo_aula,
                "numeroMaquinas": getattr(e, "numero_maquinas", None),
                "descripcion": e.descripcion()}

    @staticmethod
    def asignacion(a):
        return {"id": a.id,
                "docenteCedula": a.docente.cedula, "docenteNombre": a.docente.nombre,
                "materiaCodigo": a.materia.codigo, "materiaNombre": a.materia.nombre,
                "usarLab": a.materia.usar_lab,
                "facultadCodigo": a.curso.carrera.facultad.codigo,
                "carreraCodigo": a.curso.carrera.codigo, "carreraNombre": a.curso.carrera.nombre,
                "paralelo": a.curso.paralelo, "semestre": a.curso.semestre, "periodo": a.curso.periodo,
                "dia": a.horario.dia, "horaInicio": a.horario.hora_inicio, "horaFin": a.horario.hora_fin,
                "materiaNivel": a.materia.nivel, "turno": a.horario.turno(),
                "espacioId": a.espacio.id, "espacioTipo": a.espacio.tipo,
                "espacioDescripcion": a.espacio.descripcion(),
                "espacioAula": a.espacio.codigo_aula, "espacioEdificio": a.espacio.codigo_edificio}
