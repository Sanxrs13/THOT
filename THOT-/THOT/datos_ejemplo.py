"""Datos de ejemplo del primer arranque.

[Creacional: Builder] se construye por pasos (cada paso puede depender del anterior) y al final
se entrega un diccionario de listas, con las mismas claves que usa Sistema.
"""
from modelo import (Administrador, Aula, Carrera, Director, Docente, Estudiante, Facultad, Laboratorio,
                    Materia, Presidente)


class ConstructorDatosEjemplo:
    def __init__(self, clave="Thot2026"):
        self._clave = clave
        self._d = {"facultades": [], "carreras": [], "usuarios": [], "espacios": [],
                   "materias": [], "cursos": [], "horarios": [], "asignaciones": []}

    def con_estructura_academica(self):
        fcc = Facultad("Facultad de Ciencias de la Vida y Tecnologias", "FCVT")
        fing = Facultad("Facultad de Ingenieria", "FING")
        isw = Carrera("Ingenieria en Software", "ISW01", fcc)
        iti = Carrera("Tecnologias de la Informacion", "TIC01", fcc)
        civ = Carrera("Ingenieria Civil", "CIV01", fing)
        self._d["facultades"] = [fcc, fing]
        self._d["carreras"] = [isw, iti, civ]
        return self

    def con_usuarios(self):
        isw = self._d["carreras"][0]
        c = self._clave
        self._d["usuarios"] = [
            Administrador("1300000001", "Administrador THOT", c, "Primero", isw),
            Director("1300000002", "Diana Director", c, "Primero", isw),
            Presidente("1300000003", "Carlos Presidente", c, "Primero", isw),
            Docente("1300000004", "Luis Docente", c, "Primero", isw),
            Docente("1300000006", "Marta Docente", c, "Primero", isw),
            Estudiante("1300000005", "Ana Estudiante", c, "Tercero", isw),
        ]
        return self

    def con_espacios(self):
        self._d["espacios"] = [Aula("A", 35, 101), Laboratorio("B", 40, 201, 25), Aula("A", 40, 102)]
        return self

    def con_materias(self):
        isw = self._d["carreras"][0]
        self._d["materias"] = [
            Materia("Programacion Estructurada", "PRG-101", 4, isw, True),
            Materia("Base de Datos", "BDD-102", 4, isw, True),
            Materia("Redes de Computadoras", "RED-103", 3, isw, False),
        ]
        return self

    def construir(self):
        return self._d


def datos_de_ejemplo(clave="Thot2026"):
    return (ConstructorDatosEjemplo(clave).con_estructura_academica().con_usuarios()
            .con_espacios().con_materias().construir())
