"""Vistas: convierten los objetos del dominio en los diccionarios JSON que consume la web.

[sobrecarga] Python no tiene sobrecarga de metodos; singledispatch elige la funcion segun el
TIPO del argumento: vista(facultad), vista(usuario), vista(espacio)... Los nombres de los
campos (facultadCodigo, usarLab, ...) son los que lee el JavaScript, no deben cambiar.
"""
from functools import singledispatch

from modelo import Asignacion, Carrera, EspacioEstudio, Facultad, Materia, Usuario


@singledispatch
def vista(objeto):
    raise TypeError(f"No hay vista para {type(objeto).__name__}")


@vista.register
def _(f: Facultad):
    return {"nombre": f.nombre, "codigo": f.codigo}


@vista.register
def _(c: Carrera):
    return {"nombre": c.nombre, "codigo": c.codigo,
            "facultadCodigo": c.facultad.codigo, "facultadNombre": c.facultad.nombre}


@vista.register
def _(u: Usuario):
    return {"nombre": u.nombre, "cedula": u.cedula, "correo": u.correo, "nivel": u.nivel,
            "rol": u.tipo,
            "facultadCodigo": u.facultad.codigo, "facultadNombre": u.facultad.nombre,
            "carreraCodigo": u.carrera.codigo, "carreraNombre": u.carrera.nombre}


@vista.register
def _(m: Materia):
    return {"nombre": m.nombre, "codigo": m.codigo, "creditos": m.creditos, "usarLab": m.usar_lab,
            "facultadCodigo": m.carrera.facultad.codigo, "facultadNombre": m.carrera.facultad.nombre,
            "carreraCodigo": m.carrera.codigo, "carreraNombre": m.carrera.nombre}


@vista.register
def _(e: EspacioEstudio):
    propios = e.atributos_especificos()                                                   
    return {"id": e.id, "tipo": e.tipo, "codigoEdificio": e.codigo_edificio,
            "capacidad": e.capacidad, "codigoAula": propios.get("codigo_aula"),
            "numeroMaquinas": propios.get("numero_maquinas"),
            "descripcion": e.descripcion()}


@vista.register
def _(a: Asignacion):
    return {"id": a.id,
            "docenteCedula": a.docente.cedula, "docenteNombre": a.docente.nombre,
            "materiaCodigo": a.materia.codigo, "materiaNombre": a.materia.nombre,
            "usarLab": a.materia.usar_lab,
            "facultadCodigo": a.curso.carrera.facultad.codigo,
            "carreraCodigo": a.curso.carrera.codigo, "carreraNombre": a.curso.carrera.nombre,
            "paralelo": a.curso.paralelo, "semestre": a.curso.semestre, "periodo": a.curso.periodo,
            "dia": a.horario.dia, "horaInicio": a.horario.hora_inicio, "horaFin": a.horario.hora_fin,
            "espacioId": a.espacio.id, "espacioTipo": a.espacio.tipo,
            "espacioDescripcion": a.espacio.descripcion()}
