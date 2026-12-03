"""Contrasenas y autenticacion. Las contrasenas nunca se guardan en texto plano."""
import hashlib
import hmac
import os
from abc import ABC, abstractmethod


                                                                         
class Hasheador(ABC):
    @abstractmethod
    def crear(self, contrasena: str) -> str:
        pass

    @abstractmethod
    def verificar(self, contrasena: str, guardado: str) -> bool:
        pass


                                                                      
class HasheadorPBKDF2(Hasheador):
    ITERACIONES = 120_000

    def crear(self, contrasena):
        sal = os.urandom(16)
        h = hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), sal, self.ITERACIONES)
        return sal.hex() + "$" + h.hex()

    def verificar(self, contrasena, guardado):
        try:
            sal_hex, h_hex = guardado.split("$")
            h = hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"),
                                    bytes.fromhex(sal_hex), self.ITERACIONES)
            return hmac.compare_digest(h.hex(), h_hex)
        except ValueError:
            return False


HASHEADOR_POR_DEFECTO = HasheadorPBKDF2()


def crear_hash(contrasena: str) -> str:                                                   
    return HASHEADOR_POR_DEFECTO.crear(contrasena)


def verificar_hash(contrasena: str, guardado: str) -> bool:
    return HASHEADOR_POR_DEFECTO.verificar(contrasena, guardado)


        
class Autenticador(ABC):
    @abstractmethod
    def autenticar(self, usuarios, identificador, clave):
        """Devuelve el usuario si las credenciales son correctas, o None."""


     
class ServicioAutenticacion(Autenticador):
    def autenticar(self, usuarios, identificador, clave):
        """El usuario puede escribir su cedula o su correo institucional."""
        ident = identificador.strip().lower()
        for u in usuarios:
            if ident in (u.cedula, u.correo.lower()) and u.validar_contrasena(clave):
                return u
        return None
