"""Constantes y funciones de apoyo compartidas por todo el modelo."""
import inspect

NIVELES = ["Primero", "Segundo", "Tercero", "Cuarto", "Quinto",
           "Sexto", "Séptimo", "Octavo", "Noveno", "Décimo"]
DOMINIO_CORREO = "uleam.com"
PARALELOS = ["A", "B", "C"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]


def subclases_concretas(base):
    """[O] Busca todas las subclases concretas (no abstractas) de una clase base."""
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


def clase_concreta(base, nombre):
    """Devuelve la subclase concreta de `base` llamada `nombre`, o None si no existe."""
    for clase in subclases_concretas(base):
        if clase.__name__ == nombre:
            return clase
    return None


def sin_tilde(texto: str) -> str:
    return texto.strip().lower().translate(str.maketrans("áéíóú", "aeiou"))


def normalizar_nivel(nivel: str) -> str:
    """Acepta 'Septimo' o 'séptimo' y devuelve la forma oficial ('Séptimo'); '' si no existe."""
    for n in NIVELES:
        if sin_tilde(n) == sin_tilde(nivel):
            return n
    return ""


def buscar(lista, atributo, valor):
    for x in lista:
        if getattr(x, atributo) == valor:
            return x
    raise KeyError(f"{atributo}={valor!r} no existe")


def entero(valor, campo):
    """Convierte a int o lanza ValueError con un mensaje claro (los booleanos no cuentan)."""
    try:
        if isinstance(valor, bool):
            raise ValueError
        return int(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{campo} debe ser un numero entero")


def texto(d, campo, etiqueta=None):
    valor = d.get(campo, "")
    if not isinstance(valor, str):
        raise ValueError(f"{etiqueta or campo} no es valido")
    return valor
