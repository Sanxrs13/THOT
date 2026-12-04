from abc import ABC, abstractmethod

class EspacioEstudio(ABC):
    def __init__(self, codigo_edificio: str, capacidad: int):
        if not codigo_edificio.strip():
            raise ValueError("Debe ingresar el codigo del edificio")
        if capacidad <= 29:
            raise ValueError("La capacidad debe ser mayor que 29")
        self.codigo_edificio = codigo_edificio.strip()
        self.capacidad = capacidad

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

    def datos(self):
        return {"tipo": self.tipo, "codigo_edificio": self.codigo_edificio,
                "capacidad": self.capacidad}

    @classmethod
    @abstractmethod
    def desde_datos(cls, d, datos=None):
        pass

class Aula(EspacioEstudio):
    def __init__(self, codigo_edificio, capacidad, codigo_aula: int):
        if not isinstance(codigo_aula, int) or codigo_aula <= 99:
            raise ValueError("El codigo del aula tiene que ser de 3 digitos")
        super().__init__(codigo_edificio, capacidad)
        self.codigo_aula = codigo_aula

    @property
    def id(self):
        return f"{self.codigo_edificio}-{self.codigo_aula}"

    def descripcion(self):
        return f"Aula {self.codigo_aula} del edificio {self.codigo_edificio} (capacidad {self.capacidad})"

    def admite(self, materia):
        return not materia.requiere_laboratorio()

    def datos(self):
        d = super().datos()
        d["codigo_aula"] = self.codigo_aula
        return d

    @classmethod
    def desde_datos(cls, d, datos=None):
        return cls(d["codigo_edificio"], d["capacidad"], d["codigo_aula"])

class Laboratorio(Aula):
    def __init__(self, codigo_edificio, capacidad, codigo_aula, numero_maquinas: int):
        if numero_maquinas < (capacidad / 2):
            raise ValueError("Debe haber al menos la mitad de maquinas respecto a la capacidad")
        super().__init__(codigo_edificio, capacidad, codigo_aula)
        self.numero_maquinas = numero_maquinas

    def descripcion(self):
        return f"Laboratorio {self.codigo_aula} del edificio {self.codigo_edificio} ({self.numero_maquinas} maquinas)"

    def admite(self, materia):
        return True

    def datos(self):
        d = super().datos()
        d["numero_maquinas"] = self.numero_maquinas
        return d

    @classmethod
    def desde_datos(cls, d, datos=None):
        return cls(d["codigo_edificio"], d["capacidad"], d["codigo_aula"], d["numero_maquinas"])

