from abc import ABC, abstractmethod
import re
from .academico import Facultad, Carrera
from .utilidades import normalizar_nivel, DOMINIO_CORREO, _buscar
from .seguridad import verificar_hash

class Usuario(ABC):
    PIDE_FACULTAD = False
    PIDE_CARRERA = False
    PIDE_NIVEL = False
    ETIQUETA = "Usuario"          # nombre que se muestra en la web

    def __init__(self, cedula: str, nombre: str, contrasena: str, facultad: Facultad = None,
                 carrera: Carrera = None, nivel: str = None, clave_hash: str = None,
                 estricto: bool = True):
        # estricto=False solo al leer datos.json: tolera usuarios guardados con una version anterior
        # (por ejemplo un coordinador sin carrera) para que el sistema arranque y se puedan corregir
        cedula = str(cedula).strip()
        if not re.fullmatch(r"\d{10}", cedula):
            raise ValueError("La cedula debe tener exactamente 10 digitos")
        if not nombre.strip():
            raise ValueError("Debe ingresar un nombre")
        if self.PIDE_CARRERA:
            if isinstance(carrera, Carrera):
                if facultad is not None and facultad is not carrera.facultad:
                    raise ValueError("La carrera no pertenece a la facultad seleccionada")
                facultad = carrera.facultad
            elif estricto:
                raise ValueError("Debe seleccionar una carrera registrada")
            else:
                carrera = None
        else:
            carrera = None
        if self.PIDE_FACULTAD:
            if not isinstance(facultad, Facultad):
                if estricto:
                    raise ValueError("Debe seleccionar una facultad registrada")
                facultad = None
        else:
            facultad = None
        if self.PIDE_NIVEL:
            if normalizar_nivel(nivel or ""):
                nivel = normalizar_nivel(nivel)
            elif estricto:
                raise ValueError("Debe seleccionar el nivel del estudiante")
            else:
                nivel = None
        else:
            nivel = None
        if clave_hash is None:
            if len(contrasena.strip()) < 6:
                raise ValueError("La contrasena debe tener al menos 6 caracteres")
            clave_hash = None
            contrasena_guardada = contrasena.strip()
        elif "$" in str(clave_hash):
            # Compatibilidad: los JSON antiguos guardaban un hash irreversible.
            contrasena_guardada = None
        else:
            # Nuevo formato: guardar el texto literal para que sea visible en JSON.
            contrasena_guardada = str(clave_hash)
            clave_hash = None
        self.cedula = cedula
        self.nombre = nombre.strip()
        self.facultad = facultad
        self.carrera = carrera
        self.nivel = nivel
        self.__clave_hash = clave_hash
        self.__contrasena = contrasena_guardada

    # el correo se genera a partir de la cedula: 1315155661@uleam.com
    @property
    def correo(self):
        return f"{self.cedula}@{DOMINIO_CORREO}"

    def validar_contrasena(self, contrasena):
        if self.__clave_hash is not None:
            return verificar_hash(contrasena, self.__clave_hash)
        return contrasena == self.__contrasena

    def clave_hash(self):
        # Mantiene compatible el flujo de edición de usuarios existente.
        return self.__clave_hash if self.__clave_hash is not None else self.__contrasena

    def migrar_contrasena_legada(self, contrasena):
        """Tras un login válido, cambia el hash legado por el valor visible en JSON."""
        if self.__clave_hash is not None:
            self.__clave_hash = None
            self.__contrasena = contrasena
            return True
        return False

    @property
    def tipo(self):
        return type(self).__name__

    # metodo abstracto: cada tipo de usuario define su rol
    @abstractmethod
    def rol(self) -> str:
        pass

    def __str__(self):
        return f"{self.nombre} ({self.rol()})"

    # [O][L]
    def datos(self):
        datos = {"tipo": self.tipo, "cedula": self.cedula, "nombre": self.nombre,
                 "facultad": self.facultad.codigo if self.facultad else None,
                 "carrera": self.carrera.codigo if self.carrera else None,
                 "nivel": self.nivel}
        if self.__clave_hash is not None:
            datos["clave_hash"] = self.__clave_hash
        else:
            datos["contrasena"] = self.__contrasena
        return datos

    @classmethod
    def desde_datos(cls, d, datos=None):
        carrera = _buscar(datos["carreras"], "codigo", d["carrera"]) if d.get("carrera") else None
        facultad = _buscar(datos["facultades"], "codigo", d["facultad"]) if d.get("facultad") else None
        if facultad is None and carrera is not None:      # json de versiones anteriores: no guardaba la facultad
            facultad = carrera.facultad
        credencial = d.get("contrasena", d.get("clave_hash", ""))
        return cls(d["cedula"], d["nombre"], "", facultad, carrera, d.get("nivel"),
                   clave_hash=credencial, estricto=False)

class Estudiante(Usuario):
    PIDE_FACULTAD = PIDE_CARRERA = PIDE_NIVEL = True
    ETIQUETA = "Estudiante"

    def rol(self):
        return "estudiante"

class Docente(Usuario):
    PIDE_FACULTAD = True
    ETIQUETA = "Docente"

    def rol(self):
        return "docente"

class DirectorFacultad(Usuario):
    PIDE_FACULTAD = True
    ETIQUETA = "Director de facultad"

    def rol(self):
        return "director de facultad"

class Coordinador(Usuario):
    PIDE_FACULTAD = PIDE_CARRERA = True
    ETIQUETA = "Coordinador de carrera"

    def rol(self):
        return "coordinador de carrera"

class Administrador(DirectorFacultad, Coordinador):
    PIDE_FACULTAD = PIDE_CARRERA = PIDE_NIVEL = False
    ETIQUETA = "Administrador"

    def rol(self):
        return f"administrador ({DirectorFacultad.rol(self)} y {Coordinador.rol(self)})"

