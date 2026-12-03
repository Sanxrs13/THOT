"""Espacios de estudio: Aula y Laboratorio (polimorfismo con clase abstracta)."""
from abc import abstractmethod

from .base import Entidad
from .utilidades import clase_concreta, entero, subclases_concretas


class EspacioEstudio(Entidad):
    CAPACIDAD_MINIMA = 30

    def __init__(self, codigo_edificio: str, capacidad: int):
        if not codigo_edificio.strip():
            raise ValueError("Debe ingresar el codigo del edificio")
        if capacidad < self.CAPACIDAD_MINIMA:
            raise ValueError("La capacidad debe ser mayor que 29")
        self._codigo_edificio = codigo_edificio.strip()
        self._capacidad = capacidad

    @property
    def codigo_edificio(self):
        return self._codigo_edificio

    @property
    def capacidad(self):
        return self._capacidad

    @abstractmethod
    def descripcion(self) -> str:
        pass

    @abstractmethod
    def admite(self, materia) -> bool:
        pass

    @property
    def tipo(self):
        return type(self).__name__

    @property
    @abstractmethod
    def id(self) -> str:
        pass

    def atributos_especificos(self) -> dict:
        """Datos propios de cada tipo de espacio. Quien los muestra no necesita conocer las subclases."""
        return {}

                                                                                     
    def datos(self):
        return {"tipo": self.tipo, "codigo_edificio": self.codigo_edificio,
                "capacidad": self.capacidad, **self.atributos_especificos()}

    @classmethod
    @abstractmethod
    def desde_datos(cls, d, datos=None):
        pass

    @classmethod
    @abstractmethod
    def desde_peticion(cls, edificio, capacidad, codigo_aula, d):
        """Construye el espacio a partir de lo que llega de la web (`d` trae los campos extra)."""


class Aula(EspacioEstudio):
    CODIGO_AULA_MIN = 100

    def __init__(self, codigo_edificio, capacidad, codigo_aula: int):
        if not isinstance(codigo_aula, int) or codigo_aula < self.CODIGO_AULA_MIN:
            raise ValueError("El codigo del aula tiene que ser de 3 digitos")
        super().__init__(codigo_edificio, capacidad)
        self._codigo_aula = codigo_aula

    @property
    def codigo_aula(self):
        return self._codigo_aula

    @property
    def id(self):
        return f"{self.codigo_edificio}-{self.codigo_aula}"

    def descripcion(self):
        return f"Aula {self.codigo_aula} del edificio {self.codigo_edificio} (capacidad {self.capacidad})"

    def admite(self, materia):
        return not materia.requiere_laboratorio()

    def atributos_especificos(self):
        return {**super().atributos_especificos(), "codigo_aula": self.codigo_aula}

    @classmethod
    def desde_datos(cls, d, datos=None):
        return cls(d["codigo_edificio"], d["capacidad"], d["codigo_aula"])

    @classmethod
    def desde_peticion(cls, edificio, capacidad, codigo_aula, d):
        return cls(edificio, capacidad, codigo_aula)


                                                         
class Laboratorio(Aula):
    def __init__(self, codigo_edificio, capacidad, codigo_aula, numero_maquinas: int):
        if numero_maquinas < (capacidad / 2):
            raise ValueError("Debe haber al menos la mitad de maquinas respecto a la capacidad")
        super().__init__(codigo_edificio, capacidad, codigo_aula)
        self._numero_maquinas = numero_maquinas

    @property
    def numero_maquinas(self):
        return self._numero_maquinas

    def descripcion(self):
        return f"Laboratorio {self.codigo_aula} del edificio {self.codigo_edificio} ({self.numero_maquinas} maquinas)"

    def admite(self, materia):
        return True

    def atributos_especificos(self):
        return {**super().atributos_especificos(), "numero_maquinas": self.numero_maquinas}

    @classmethod
    def desde_datos(cls, d, datos=None):
        return cls(d["codigo_edificio"], d["capacidad"], d["codigo_aula"], d["numero_maquinas"])

    @classmethod
    def desde_peticion(cls, edificio, capacidad, codigo_aula, d):
        return cls(edificio, capacidad, codigo_aula,
                   entero(d.get("numeroMaquinas"), "El numero de maquinas"))


                                                                                            
class FabricaEspacios:
    @staticmethod
    def tipos():
        return [c.__name__ for c in subclases_concretas(EspacioEstudio)]

    @staticmethod
    def clase_de(tipo: str):
        clase = clase_concreta(EspacioEstudio, tipo)
        if clase is None:
            raise ValueError("Tipo de espacio no valido")
        return clase

    @classmethod
    def crear(cls, tipo, edificio, capacidad, codigo_aula, d):
        return cls.clase_de(tipo).desde_peticion(edificio, capacidad, codigo_aula, d)
