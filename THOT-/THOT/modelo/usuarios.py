"""Usuarios del sistema. Cada rol es una subclase de Usuario (herencia + polimorfismo)."""
import re
from abc import abstractmethod

from .academico import Carrera
from .base import Entidad
from .seguridad import HASHEADOR_POR_DEFECTO, Hasheador
from .utilidades import DOMINIO_CORREO, buscar, clase_concreta, normalizar_nivel, subclases_concretas


                                                           
class Usuario(Entidad):
    LONGITUD_CEDULA = 10
    LONGITUD_MIN_CONTRASENA = 6

    def __init__(self, cedula: str, nombre: str, contrasena: str, nivel: str,
                 carrera: Carrera, clave_hash: str = None, hasheador: Hasheador = None):
        cedula = str(cedula).strip()
        if not re.fullmatch(r"\d{10}", cedula):
            raise ValueError("La cedula debe tener exactamente 10 digitos")
        if not nombre.strip():
            raise ValueError("Debe ingresar un nombre")
        if not normalizar_nivel(nivel):
            raise ValueError("Nivel no valido")
        if not isinstance(carrera, Carrera):
            raise ValueError("Debe seleccionar una carrera registrada")
                                                                  
        self.__hasheador = hasheador or HASHEADOR_POR_DEFECTO
        if clave_hash is None:
            if len(contrasena.strip()) < self.LONGITUD_MIN_CONTRASENA:
                raise ValueError("La contrasena debe tener al menos 6 caracteres")
            clave_hash = self.__hasheador.crear(contrasena.strip())
        self._cedula = cedula
        self._nombre = nombre.strip()
        self._nivel = normalizar_nivel(nivel)
        self._carrera = carrera
        self.__clave_hash = clave_hash

    @property
    def cedula(self):
        return self._cedula

    @property
    def nombre(self):
        return self._nombre

    @property
    def nivel(self):
        return self._nivel

    @property
    def carrera(self):
        return self._carrera

                                                                     
    @property
    def correo(self):
        return f"{self.cedula}@{DOMINIO_CORREO}"

    @property
    def facultad(self):
        return self.carrera.facultad

    def validar_contrasena(self, contrasena):
        return self.__hasheador.verificar(contrasena, self.__clave_hash)

    @property
    def clave_hash(self):
        """Solo lectura: se usa para guardar en el json y para conservar la clave al editar."""
        return self.__clave_hash

    @property
    def tipo(self):
        return type(self).__name__

                                                                                    
    def es_docente(self) -> bool:
        return False

                                                          
    @abstractmethod
    def rol(self) -> str:
        pass

    def __str__(self):
        return f"{self.nombre} ({self.rol()})"

    def datos(self):
        return {"tipo": self.tipo, "cedula": self.cedula, "nombre": self.nombre,
                "nivel": self.nivel, "carrera": self.carrera.codigo,
                "clave_hash": self.__clave_hash}

    @classmethod
    def desde_datos(cls, d, datos=None):
        carrera = buscar(datos["carreras"], "codigo", d["carrera"])
        return cls(d["cedula"], d["nombre"], "", d["nivel"], carrera, clave_hash=d["clave_hash"])


class Estudiante(Usuario):
    def rol(self):
        return "estudiante"


class Docente(Usuario):
    def rol(self):
        return "docente"

    def es_docente(self):
        return True


class Director(Usuario):
    def rol(self):
        return "director"


class Presidente(Usuario):
    def rol(self):
        return "presidente"


                                                                       
class Administrador(Director, Presidente):
    def rol(self):
        return f"administrador ({Director.rol(self)} y {Presidente.rol(self)})"


                                                                                    
                                                                                  
class FabricaUsuarios:
    @staticmethod
    def roles():
        return [c.__name__ for c in subclases_concretas(Usuario)]

    @staticmethod
    def clase_de(rol: str):
        clase = clase_concreta(Usuario, rol)
        if clase is None:
            raise ValueError("Rol no valido")
        return clase

    @classmethod
    def crear(cls, rol, cedula, nombre, contrasena, nivel, carrera, clave_hash=None, hasheador=None):
        return cls.clase_de(rol)(cedula, nombre, contrasena, nivel, carrera,
                                 clave_hash=clave_hash, hasheador=hasheador)
