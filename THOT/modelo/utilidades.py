import inspect
import re

def subclases_concretas(base):
    encontradas = []
    nivel = [base]
    while nivel:
        siguiente = []
        for clase in nivel:
            for sub in clase.__subclasses__():
                if sub not in encontradas and sub not in siguiente:
                    siguiente.append(sub)
        encontradas.extend(siguiente)
        nivel = siguiente
    return [c for c in encontradas if not inspect.isabstract(c)]

PATRON_EDIFICIO = re.compile(r"B\d{2}")

def normalizar_edificio(edificio: str) -> str:
    """'b16' -> 'B16'. Devuelve '' si esta vacio y lanza ValueError si no tiene el formato B + 2 digitos."""
    e = str(edificio or "").strip().upper()
    if e and not PATRON_EDIFICIO.fullmatch(e):
        raise ValueError("El edificio debe tener el formato B seguido de 2 digitos (ej. B16)")
    return e

def validar_codigo_carrera(codigo: str, facultad) -> str:
    """El codigo de la carrera es CODIGO_FACULTAD-NN (ej. FCVT-01)."""
    c = codigo.strip().upper()
    if not re.fullmatch(re.escape(facultad.codigo.upper()) + r"-\d{2}", c):
        raise ValueError(f"El codigo de la carrera debe tener el formato {facultad.codigo}-NN (ej. {facultad.codigo}-01)")
    return c

def _buscar(lista, atributo, valor):
    for x in lista:
        if getattr(x, atributo) == valor:
            return x
    raise KeyError(f"{atributo}={valor!r} no existe")

NIVELES = ["Primero", "Segundo", "Tercero", "Cuarto", "Quinto",
           "Sexto", "Séptimo", "Octavo", "Noveno", "Décimo"]

DOMINIO_CORREO = "uleam.com"

def _sin_tilde(texto: str) -> str:
    return texto.strip().lower().translate(str.maketrans("áéíóú", "aeiou"))

def normalizar_nivel(nivel: str) -> str:
    """Acepta 'Septimo' o 'séptimo' y devuelve la forma oficial ('Séptimo'); '' si no existe."""
    for n in NIVELES:
        if _sin_tilde(n) == _sin_tilde(nivel):
            return n
    return ""

HORAS_MIN, HORAS_MAX = 2, 5

HORAS_MIN, HORAS_MAX = 2, 5

def partir_horas(horas: int):
    """Reparte las horas semanales en sesiones de 2 o 3 horas: 2->[2], 3->[3], 4->[2,2], 5->[3,2].
    Devuelve None si no se puede (por ejemplo 1 hora)."""
    return {0: [], 2: [2], 3: [3], 4: [2, 2], 5: [3, 2]}.get(horas)

PARALELOS = ["A", "B", "C"]

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

HORA_INICIO_DIA, HORA_CORTE, HORA_FIN_DIA = 7, 13, 20

HORA_INICIO_DIA, HORA_CORTE, HORA_FIN_DIA = 7, 13, 20

HORA_INICIO_DIA, HORA_CORTE, HORA_FIN_DIA = 7, 13, 20

TURNOS = {"Matutino": (HORA_INICIO_DIA, HORA_CORTE), "Vespertino": (HORA_CORTE, HORA_FIN_DIA)}

