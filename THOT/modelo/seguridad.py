import hashlib
import hmac
import os

def crear_hash(contrasena: str) -> str:
    sal = os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), sal, 120_000)
    return sal.hex() + "$" + h.hex()

def verificar_hash(contrasena: str, guardado: str) -> bool:
    try:
        sal_hex, h_hex = guardado.split("$")
        h = hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), bytes.fromhex(sal_hex), 120_000)
        return hmac.compare_digest(h.hex(), h_hex)
    except ValueError:
        return False

class ServicioAutenticacion:
    def autenticar(self, usuarios, identificador, clave):
        """El usuario puede escribir su cedula o su correo institucional."""
        ident = identificador.strip().lower()
        for u in usuarios:
            if ident in (u.cedula, u.correo.lower()) and u.validar_contrasena(clave):
                return u
        return None

