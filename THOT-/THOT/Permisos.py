MODULOS = ["horarios", "materias", "usuarios", "carreras", "facultades", "espacios", "asignadas"]

_TODO = {"ver", "gestionar"}
_VER = {"ver"}

PERMISOS = {

    "Administrador": {m: _TODO for m in MODULOS},


    "Director": {
        "horarios": _TODO, "materias": _TODO, "usuarios": _VER, "carreras": _VER,
        "facultades": _VER, "espacios": _VER, "asignadas": _VER,
    },


    "Presidente": {
        "horarios": _TODO, "materias": _VER, "usuarios": _VER, "carreras": _VER,
        "facultades": _VER, "espacios": _VER, "asignadas": _VER,
    },


    "Docente": {"horarios": _VER, "materias": _VER, "asignadas": _VER},


    "Estudiante": {"horarios": _VER},
}


def permisos_de(rol: str) -> dict:
    return PERMISOS.get(rol, {})


def puede(rol: str, modulo: str, accion: str = "ver") -> bool:
    return accion in permisos_de(rol).get(modulo, set())
