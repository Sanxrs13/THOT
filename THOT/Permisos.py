MODULOS = ["horarios", "materias", "usuarios", "carreras", "facultades", "espacios", "asignadas"]

_TODO = {"ver", "gestionar"}
_VER = {"ver"}

PERMISOS = {
    # Administrador: acceso total
    "Administrador": {m: _TODO for m in MODULOS},

    # Director de facultad: registra y modifica carreras, aulas y laboratorios; el resto solo lo consulta
    "DirectorFacultad": {
        "carreras": _TODO, "espacios": _TODO,
        "horarios": _VER, "materias": _VER, "usuarios": _VER, "facultades": _VER, "asignadas": _VER,
    },

    # Coordinador (de carrera): agrega y modifica usuarios y materias; el resto solo lo consulta
    "Coordinador": {
        "usuarios": _TODO, "materias": _TODO,
        "horarios": _VER, "carreras": _VER, "facultades": _VER, "espacios": _VER, "asignadas": _VER,
    },

    # Docente: ve horarios, materias y sus materias asignadas
    "Docente": {"horarios": _VER, "materias": _VER, "asignadas": _VER},

    # Estudiante: solo puede ver los horarios
    "Estudiante": {"horarios": _VER},
}


def permisos_de(rol: str) -> dict:
    return PERMISOS.get(rol, {})


def puede(rol: str, modulo: str, accion: str = "ver") -> bool:
    return accion in permisos_de(rol).get(modulo, set())
