"""Compatibilidad: el modelo ahora vive en el paquete `modelo/` (una responsabilidad por archivo).

    modelo/utilidades.py     constantes y funciones de apoyo
    modelo/base.py           clase abstracta Entidad
    modelo/seguridad.py      Hasheador, Autenticador
    modelo/academico.py      Facultad, Carrera, Materia, Curso, Horario
    modelo/usuarios.py       Usuario y sus roles, FabricaUsuarios
    modelo/espacios.py       EspacioEstudio, Aula, Laboratorio, FabricaEspacios
    modelo/asignaciones.py   Asignacion, reglas, filtros, observadores, ServicioAsignaciones

Este archivo solo reexporta los nombres para que los imports antiguos sigan funcionando.
"""
from modelo import *                                                    
from modelo import buscar as _buscar                                                 
