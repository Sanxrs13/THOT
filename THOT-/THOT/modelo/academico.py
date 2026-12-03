"""Estructura academica: Facultad -> Carrera -> Materia, y Curso / Horario.

Encapsulamiento: los atributos son privados y se leen con @property (solo lectura).
Las clases que se pueden editar (Facultad, Carrera, Materia) lo hacen con actualizar(),
que valida TODO antes de cambiar nada (nunca queda un objeto a medias).
"""
from .base import Entidad
from .utilidades import DIAS, buscar, normalizar_nivel


class Facultad(Entidad):
    def __init__(self, nombre: str, codigo: str):
        self.actualizar(nombre, codigo)

    def actualizar(self, nombre: str, codigo: str):
        if not nombre.strip():
            raise ValueError("Debe ingresar el nombre de la facultad")
        if not codigo.strip():
            raise ValueError("Debe ingresar el codigo de la facultad")
        self._nombre = nombre.strip()
        self._codigo = codigo.strip()

    @property
    def nombre(self):
        return self._nombre

    @property
    def codigo(self):
        return self._codigo

    def datos(self):
        return {"nombre": self.nombre, "codigo": self.codigo}

    @classmethod
    def desde_datos(cls, d, datos=None):
        return cls(d["nombre"], d["codigo"])


class Carrera(Entidad):
    def __init__(self, nombre: str, codigo: str, facultad: Facultad):
        self.actualizar(nombre, codigo, facultad)

    def actualizar(self, nombre: str, codigo: str, facultad: Facultad):
        if not nombre.strip():
            raise ValueError("Debe ingresar el nombre de la carrera")
        if not codigo.strip():
            raise ValueError("Debe ingresar el codigo de la carrera")
        if not isinstance(facultad, Facultad):
            raise ValueError("Debe seleccionar una facultad registrada")
        self._nombre = nombre.strip()
        self._codigo = codigo.strip()
        self._facultad = facultad                                                              

    @property
    def nombre(self):
        return self._nombre

    @property
    def codigo(self):
        return self._codigo

    @property
    def facultad(self):
        return self._facultad

    def datos(self):
        return {"nombre": self.nombre, "codigo": self.codigo, "facultad": self.facultad.codigo}

    @classmethod
    def desde_datos(cls, d, datos=None):
        return cls(d["nombre"], d["codigo"], buscar(datos["facultades"], "codigo", d["facultad"]))


class Materia(Entidad):
    CREDITOS_MIN, CREDITOS_MAX = 1, 20

    def __init__(self, nombre: str, codigo: str, creditos: int, carrera: Carrera, usar_lab: bool = False):
        self.actualizar(nombre, codigo, creditos, carrera, usar_lab)

    def actualizar(self, nombre, codigo, creditos, carrera, usar_lab=False):
        if not nombre.strip():
            raise ValueError("Debe ingresar un nombre")
        if not codigo.strip():
            raise ValueError("Debe ingresar un codigo")
        if (not isinstance(creditos, int) or isinstance(creditos, bool)
                or not self.CREDITOS_MIN <= creditos <= self.CREDITOS_MAX):
            raise ValueError("Los creditos deben ser un numero entre 1 y 20")
        if not isinstance(carrera, Carrera):
            raise ValueError("Debe seleccionar una carrera registrada")
        if not isinstance(usar_lab, bool):
            raise ValueError("Debe especificar si utiliza o no laboratorio")
        self._nombre = nombre.strip()
        self._codigo = codigo.strip()
        self._creditos = creditos
        self._carrera = carrera
        self._usar_lab = usar_lab

    @property
    def nombre(self):
        return self._nombre

    @property
    def codigo(self):
        return self._codigo

    @property
    def creditos(self):
        return self._creditos

    @property
    def carrera(self):
        return self._carrera

    @property
    def usar_lab(self):
        return self._usar_lab

    def requiere_laboratorio(self):
        return self._usar_lab

    def datos(self):
        return {"nombre": self.nombre, "codigo": self.codigo, "creditos": self.creditos,
                "carrera": self.carrera.codigo, "usar_lab": self.usar_lab}

    @classmethod
    def desde_datos(cls, d, datos=None):
        carrera = buscar(datos["carreras"], "codigo", d["carrera"])
        return cls(d["nombre"], d["codigo"], d["creditos"], carrera, d["usar_lab"])


class Curso(Entidad):
    """Inmutable: un curso no se edita, se crea otro."""

    def __init__(self, carrera: Carrera, paralelo: str, semestre: str, periodo: str):
        if not isinstance(carrera, Carrera):
            raise ValueError("Debe seleccionar una carrera")
        if not paralelo.strip():
            raise ValueError("Debe ingresar el paralelo")
        if not normalizar_nivel(semestre):
            raise ValueError("Semestre no valido")
        if not periodo.strip():
            raise ValueError("Debe ingresar el periodo")
        self._carrera = carrera
        self._paralelo = paralelo.strip().upper()
        self._semestre = normalizar_nivel(semestre)
        self._periodo = periodo.strip()

    @property
    def carrera(self):
        return self._carrera

    @property
    def paralelo(self):
        return self._paralelo

    @property
    def semestre(self):
        return self._semestre

    @property
    def periodo(self):
        return self._periodo

    def clave(self):
        return (self.carrera.codigo, self.paralelo, self.semestre, self.periodo)

    def datos(self):
        return {"carrera": self.carrera.codigo, "paralelo": self.paralelo,
                "semestre": self.semestre, "periodo": self.periodo}

    @classmethod
    def desde_datos(cls, d, datos=None):
        carrera = buscar(datos["carreras"], "codigo", d["carrera"])
        return cls(carrera, d["paralelo"], d["semestre"], d["periodo"])


class Horario(Entidad):
    """Inmutable. Horas en formato 24 h (7 a 19)."""
    HORA_MIN, HORA_MAX = 7, 19

    def __init__(self, periodo: str, dia: str, hora_inicio: int, hora_fin: int):
        if dia not in DIAS:
            raise ValueError("Dia no valido")
        if hora_inicio < self.HORA_MIN:
            raise ValueError("Las clases no pueden empezar antes de las 7:00")
        if hora_fin > self.HORA_MAX:
            raise ValueError("Las clases no pueden terminar despues de las 19:00")
        if hora_fin <= hora_inicio:
            raise ValueError("La hora de fin debe ser mayor que la de inicio")
        self._periodo = periodo.strip()
        self._dia = dia
        self._hora_inicio = hora_inicio
        self._hora_fin = hora_fin

                                                                                          
    @classmethod
    def desde_texto(cls, periodo: str, dia: str, rango: str):
        """Horario.desde_texto('2026-1', 'Lunes', '08:00-10:00')"""
        try:
            inicio, fin = (int(parte.split(":")[0]) for parte in rango.split("-"))
        except ValueError:
            raise ValueError("El rango debe tener la forma 08:00-10:00")
        return cls(periodo, dia, inicio, fin)

    @property
    def periodo(self):
        return self._periodo

    @property
    def dia(self):
        return self._dia

    @property
    def hora_inicio(self):
        return self._hora_inicio

    @property
    def hora_fin(self):
        return self._hora_fin

    def duracion(self):
        return self.hora_fin - self.hora_inicio

    def clave(self):
        return (self.periodo, self.dia, self.hora_inicio, self.hora_fin)

    def se_cruza_con(self, otro):
        return (self.periodo == otro.periodo
                and self.dia == otro.dia
                and self.hora_inicio < otro.hora_fin
                and otro.hora_inicio < self.hora_fin)

    def datos(self):
        return {"periodo": self.periodo, "dia": self.dia,
                "hora_inicio": self.hora_inicio, "hora_fin": self.hora_fin}

    @classmethod
    def desde_datos(cls, d, datos=None):
        return cls(d["periodo"], d["dia"], d["hora_inicio"], d["hora_fin"])
