from .utilidades import (normalizar_edificio, validar_codigo_carrera, _buscar, normalizar_nivel, NIVELES, HORAS_MIN, HORAS_MAX, partir_horas, PARALELOS, DIAS, HORA_INICIO_DIA, HORA_CORTE, HORA_FIN_DIA, TURNOS)

class Facultad:
    def __init__(self, nombre: str, codigo: str):
        if not nombre.strip():
            raise ValueError("Debe ingresar el nombre de la facultad")
        if not codigo.strip():
            raise ValueError("Debe ingresar el codigo de la facultad")
        self.nombre = nombre.strip()
        self.codigo = codigo.strip()

    def datos(self):
        return {"nombre": self.nombre, "codigo": self.codigo}

    @classmethod
    def desde_datos(cls, d, datos=None):
        return cls(d["nombre"], d["codigo"])

class Carrera:
    def __init__(self, nombre: str, codigo: str, facultad: Facultad, edificio: str = ""):
        if not nombre.strip():
            raise ValueError("Debe ingresar el nombre de la carrera")
        if not codigo.strip():
            raise ValueError("Debe ingresar el codigo de la carrera")
        if not isinstance(facultad, Facultad):
            raise ValueError("Debe seleccionar una facultad registrada")
        self.nombre = nombre.strip()
        self.codigo = codigo.strip()
        self.facultad = facultad
        self.edificio = normalizar_edificio(edificio)

    def datos(self):
        return {"nombre": self.nombre, "codigo": self.codigo, "facultad": self.facultad.codigo,
                "edificio": self.edificio}

    @classmethod
    def desde_datos(cls, d, datos=None):
        # "edificio" no existia en los datos antiguos: se acepta vacio
        return cls(d["nombre"], d["codigo"], _buscar(datos["facultades"], "codigo", d["facultad"]),
                   d.get("edificio", ""))

class Materia:
    def __init__(self, nombre: str, codigo: str, creditos: int, carrera: Carrera, usar_lab: bool = False,
                 nivel: str = "Primero", horas_semana: int = 4):
        if not nombre.strip():
            raise ValueError("Debe ingresar un nombre")
        if not codigo.strip():
            raise ValueError("Debe ingresar un codigo")
        if not isinstance(creditos, int) or isinstance(creditos, bool) or not 1 <= creditos <= 20:
            raise ValueError("Los creditos deben ser un numero entre 1 y 20")
        if not isinstance(carrera, Carrera):
            raise ValueError("Debe seleccionar una carrera registrada")
        if not isinstance(usar_lab, bool):
            raise ValueError("Debe especificar si utiliza o no laboratorio")
        if not normalizar_nivel(str(nivel)):
            raise ValueError("Debe seleccionar el nivel de la materia")
        if (not isinstance(horas_semana, int) or isinstance(horas_semana, bool)
                or not HORAS_MIN <= horas_semana <= HORAS_MAX):
            raise ValueError(f"Las horas por semana deben ser un numero entero entre {HORAS_MIN} y {HORAS_MAX}")
        self.nombre = nombre.strip()
        self.codigo = codigo.strip()
        self.creditos = creditos
        self.carrera = carrera
        self.usar_lab = usar_lab
        self.nivel = normalizar_nivel(str(nivel))
        self.horas_semana = horas_semana

    def requiere_laboratorio(self):
        return self.usar_lab

    def datos(self):
        return {"nombre": self.nombre, "codigo": self.codigo, "creditos": self.creditos,
                "carrera": self.carrera.codigo, "usar_lab": self.usar_lab,
                "nivel": self.nivel, "horas_semana": self.horas_semana}

    @classmethod
    def desde_datos(cls, d, datos=None):
        carrera = _buscar(datos["carreras"], "codigo", d["carrera"])
        # "nivel" y "horas_semana" no existian en los datos antiguos
        return cls(d["nombre"], d["codigo"], d["creditos"], carrera, d["usar_lab"],
                   d.get("nivel", "Primero"), d.get("horas_semana", 4))

class Curso:
    def __init__(self, carrera: Carrera, paralelo: str, semestre: str, periodo: str):
        if not isinstance(carrera, Carrera):
            raise ValueError("Debe seleccionar una carrera")
        if not paralelo.strip():
            raise ValueError("Debe ingresar el paralelo")
        if not normalizar_nivel(semestre):
            raise ValueError("Semestre no valido")
        if not periodo.strip():
            raise ValueError("Debe ingresar el periodo")
        self.carrera = carrera
        self.paralelo = paralelo.strip().upper()
        self.semestre = normalizar_nivel(semestre)
        self.periodo = periodo.strip()

    def clave(self):
        return (self.carrera.codigo, self.paralelo, self.semestre, self.periodo)

    def datos(self):
        return {"carrera": self.carrera.codigo, "paralelo": self.paralelo,
                "semestre": self.semestre, "periodo": self.periodo}

    @classmethod
    def desde_datos(cls, d, datos=None):
        carrera = _buscar(datos["carreras"], "codigo", d["carrera"])
        return cls(carrera, d["paralelo"], d["semestre"], d["periodo"])

class Horario:
    def __init__(self, periodo: str, dia: str, hora_inicio: int, hora_fin: int):
        if dia not in DIAS:
            raise ValueError("Dia no valido")
        if hora_inicio < HORA_INICIO_DIA:
            raise ValueError("Las clases no pueden empezar antes de las 7:00")
        if hora_fin > HORA_FIN_DIA:
            raise ValueError("Las clases no pueden terminar despues de las 20:00")
        if hora_fin <= hora_inicio:
            raise ValueError("La hora de fin debe ser mayor que la de inicio")
        if hora_inicio < HORA_CORTE < hora_fin:
            raise ValueError("Una clase no puede cruzar las 13:00: el horario es de 7:00 a 13:00 o de 13:00 a 20:00")
        self.periodo = periodo.strip()
        self.dia = dia
        self.hora_inicio = hora_inicio
        self.hora_fin = hora_fin

    def duracion(self):
        return self.hora_fin - self.hora_inicio

    def turno(self):
        return "Matutino" if self.hora_fin <= HORA_CORTE else "Vespertino"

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

