"""Asignaciones (docente + materia + curso + horario + espacio) y sus reglas."""
import uuid
from abc import ABC, abstractmethod

from .academico import Curso, Horario, Materia
from .espacios import EspacioEstudio
from .usuarios import Docente
from .utilidades import normalizar_nivel


                                                                             
                
                                                                             
        
class Notificador(ABC):
    @abstractmethod
    def enviar(self, destinatario: str, mensaje: str):
        pass


     
class NotificadorConsola(Notificador):
    def enviar(self, destinatario, mensaje):
        print(f"[correo a {destinatario}] {mensaje}")


                                                                                                   
class NotificadorConRegistro(Notificador):
    def __init__(self, notificador: Notificador):
        self._notificador = notificador
        self._enviados = []

    @property
    def enviados(self):
        return tuple(self._enviados)

    def enviar(self, destinatario, mensaje):
        self._notificador.enviar(destinatario, mensaje)
        self._enviados.append((destinatario, mensaje))


                                                                             
            
                                                                             
class Asignacion:
    def __init__(self, docente: Docente, materia: Materia, curso: Curso,
                 horario: Horario, espacio: EspacioEstudio, id: str = None):
        if not isinstance(docente, Docente):
            raise ValueError("Debe asignar un docente")
        if not espacio.admite(materia):
            raise ValueError("El espacio no es adecuado para la materia (requiere laboratorio)")
        self._id = id or uuid.uuid4().hex[:8]
        self._docente = docente
        self._materia = materia
        self._curso = curso
        self._horario = horario
        self._espacio = espacio

    @property
    def id(self):
        return self._id

    @property
    def docente(self):
        return self._docente

    @property
    def materia(self):
        return self._materia

    @property
    def curso(self):
        return self._curso

    @property
    def horario(self):
        return self._horario

    @property
    def espacio(self):
        return self._espacio

                                                                                          
    def reasignar_docente(self, docente: Docente):
        if not isinstance(docente, Docente):
            raise ValueError("Debe asignar un docente")
        self._docente = docente

    def reasignar_espacio(self, espacio: EspacioEstudio):
        if not espacio.admite(self._materia):
            raise ValueError("El espacio no es adecuado para la materia (requiere laboratorio)")
        self._espacio = espacio


                                                                             
                                              
                                                                             
        
class ReglaAsignacion(ABC):
    @abstractmethod
    def validar(self, nueva, existentes):
        """Lanza ValueError si la asignacion nueva no es valida."""


class MateriaDeLaCarrera(ReglaAsignacion):
    def validar(self, nueva, existentes):
        if nueva.materia.carrera is not nueva.curso.carrera:
            raise ValueError("La materia no pertenece a la carrera del curso")


class SinCruceDeEspacio(ReglaAsignacion):
    def validar(self, nueva, existentes):
        for a in existentes:
            if a.espacio is nueva.espacio and a.horario.se_cruza_con(nueva.horario):
                raise ValueError("Cruce de horario: el espacio ya esta ocupado en ese horario")


class SinCruceDeDocente(ReglaAsignacion):
    def validar(self, nueva, existentes):
        for a in existentes:
            if a.docente is nueva.docente and a.horario.se_cruza_con(nueva.horario):
                raise ValueError("Cruce de horario: el docente ya tiene otra asignacion en ese horario")


class SinCruceDeCurso(ReglaAsignacion):
    def validar(self, nueva, existentes):
        for a in existentes:
            if a.curso is nueva.curso and a.horario.se_cruza_con(nueva.horario):
                raise ValueError("Cruce de horario: el curso ya tiene otra materia en ese horario")


                                                                             
                                                                                        
                                                                             
class FiltroAsignacion(ABC):
    @abstractmethod
    def cumple(self, asignacion) -> bool:
        pass


class PorFacultad(FiltroAsignacion):
    def __init__(self, codigo):
        self._codigo = codigo

    def cumple(self, a):
        return a.curso.carrera.facultad.codigo == self._codigo


class PorCarrera(FiltroAsignacion):
    def __init__(self, codigo):
        self._codigo = codigo

    def cumple(self, a):
        return a.curso.carrera.codigo == self._codigo


class PorPeriodo(FiltroAsignacion):
    def __init__(self, periodo):
        self._periodo = periodo

    def cumple(self, a):
        return a.curso.periodo == self._periodo


class PorSemestre(FiltroAsignacion):
    def __init__(self, semestre):
        self._semestre = semestre

    def cumple(self, a):
        return a.curso.semestre == self._semestre


class PorParalelo(FiltroAsignacion):
    def __init__(self, paralelo):
        self._paralelo = paralelo.upper()

    def cumple(self, a):
        return a.curso.paralelo == self._paralelo


class PorDocente(FiltroAsignacion):
    def __init__(self, cedula):
        self._cedula = cedula

    def cumple(self, a):
        return a.docente.cedula == self._cedula


def construir_filtros(facultad="", carrera="", periodo="", semestre="", paralelo="", docente=""):
    """[sobrecarga por argumentos opcionales] solo se crean los filtros que realmente se pidieron."""
    filtros = []
    sem = normalizar_nivel(semestre) if semestre else ""
    if facultad:
        filtros.append(PorFacultad(facultad))
    if carrera:
        filtros.append(PorCarrera(carrera))
    if periodo:
        filtros.append(PorPeriodo(periodo))
    if sem:
        filtros.append(PorSemestre(sem))
    if paralelo:
        filtros.append(PorParalelo(paralelo))
    if docente:
        filtros.append(PorDocente(docente))
    return filtros


                                                                             
                                      
                                                                             
class ObservadorAsignaciones(ABC):
    @abstractmethod
    def asignacion_creada(self, asignacion: Asignacion):
        pass


class NotificarDocente(ObservadorAsignaciones):
    """Cuando se crea una asignacion avisa al docente a traves del Notificador inyectado."""

    def __init__(self, notificador: Notificador):
        self._notificador = notificador

    def asignacion_creada(self, a):
        self._notificador.enviar(
            a.docente.correo,
            f"Se le asigno {a.materia.nombre} en {a.espacio.descripcion()} "
            f"({a.horario.dia} {a.horario.hora_inicio}:00 a {a.horario.hora_fin}:00)")


           
class ServicioAsignaciones:
    def __init__(self, notificador: Notificador, reglas=None):
        self.__reglas = list(reglas) if reglas is not None else [
            MateriaDeLaCarrera(), SinCruceDeEspacio(), SinCruceDeDocente(), SinCruceDeCurso()]
        self._asignaciones = []
        self._observadores = [NotificarDocente(notificador)]

    @property
    def asignaciones(self):
        """Vista de solo lectura (tupla): para cambiar la lista se usan los metodos del servicio."""
        return tuple(self._asignaciones)

    def suscribir(self, observador: ObservadorAsignaciones):
        self._observadores.append(observador)

    def reemplazar(self, asignaciones):
        self._asignaciones[:] = asignaciones

    def validar(self, nueva, ignorar=None):
        existentes = [a for a in self._asignaciones if a is not ignorar]
        for regla in self.__reglas:
            regla.validar(nueva, existentes)

    def asignar(self, docente, materia, curso, horario, espacio):
        nueva = Asignacion(docente, materia, curso, horario, espacio)
        self.validar(nueva)
        self._asignaciones.append(nueva)
        for observador in self._observadores:
            observador.asignacion_creada(nueva)
        return nueva

    def eliminar(self, id):
        for a in self._asignaciones:
            if a.id == id:
                self._asignaciones.remove(a)
                return a
        return None

    def listar(self, filtros=()):
        """Asignaciones que cumplen TODOS los filtros, ordenadas por dia y hora."""
        res = [a for a in self._asignaciones if all(f.cumple(a) for f in filtros)]
        res.sort(key=lambda a: (a.horario.dia, a.horario.hora_inicio))
        return res
