from abc import ABC, abstractmethod


class Entidad(ABC):
    @abstractmethod
    def datos(self) -> dict:
        pass

    @classmethod
    @abstractmethod
    def desde_datos(cls, d, datos=None):
        pass
