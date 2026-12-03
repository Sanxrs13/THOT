"""Abstraccion comun: toda entidad del dominio sabe convertirse a datos y reconstruirse desde ellos."""
from abc import ABC, abstractmethod


class Entidad(ABC):
    @abstractmethod
    def datos(self) -> dict:
        """Representacion simple (diccionario) que se guarda en el json."""

    @classmethod
    @abstractmethod
    def desde_datos(cls, d, datos=None):
        """Reconstruye la entidad; `datos` trae las listas ya cargadas de las que depende."""
