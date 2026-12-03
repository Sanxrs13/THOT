"""Limita los intentos fallidos de inicio de sesion."""
import time


                                                                
class LimitadorIntentos:
    def __init__(self, maximo_fallos=5, segundos_bloqueo=30, reloj=time.time):
        self._maximo = maximo_fallos
        self._bloqueo = segundos_bloqueo
        self._reloj = reloj                                                                    
        self._estado = {}                                                                

    def segundos_restantes(self, ident):
        """0 si puede intentar; si esta bloqueado, los segundos que faltan (redondeados hacia arriba)."""
        _, hasta = self._estado.get(ident, (0, 0))
        ahora = self._reloj()
        return int(hasta - ahora) + 1 if hasta > ahora else 0

    def registrar_fallo(self, ident):
        fallos, _ = self._estado.get(ident, (0, 0))
        fallos += 1
        if fallos >= self._maximo:
            self._estado[ident] = (0, self._reloj() + self._bloqueo)
        else:
            self._estado[ident] = (fallos, 0)

    def limpiar(self, ident):
        self._estado.pop(ident, None)
