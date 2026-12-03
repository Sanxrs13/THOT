"""Repositorio: guarda en memoria una coleccion de entidades del mismo tipo."""


class NoEncontrado(Exception):
    pass


                                                                            
class Repositorio:
    def __init__(self, entidad: str, clave: str = None):
        self._entidad = entidad                                                          
        self._clave = clave                                                                  
        self._items = []

                                                                          
    def __iter__(self):
        return iter(self._items)

    def __len__(self):
        return len(self._items)

    def __contains__(self, item):
        return item in self._items

    def buscar(self, valor):
        for x in self._items:
            if getattr(x, self._clave) == valor:
                return x
        raise NoEncontrado(f"{self._entidad} no encontrado")

    def disponible(self, valor, actual=None):
        """True si ningun otro elemento usa ya esa clave (sin distinguir mayusculas)."""
        for x in self._items:
            if x is not actual and str(getattr(x, self._clave)).lower() == str(valor).lower():
                return False
        return True

    def agregar(self, item):
        self._items.append(item)

    def quitar(self, item):
        self._items.remove(item)

    def reemplazar_elemento(self, viejo, nuevo):
        self._items[self._items.index(viejo)] = nuevo

    def reemplazar(self, items):
        self._items[:] = items

    def vaciar(self):
        self._items.clear()

    def lista(self):
        return list(self._items)
