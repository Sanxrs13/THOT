from abc import ABC, abstractmethod
import uuid
from .academico import Curso, Horario, Materia, normalizar_nivel
from .usuarios import Docente
from .espacios import EspacioEstudio

class Notificador(ABC):
    @abstractmethod
    def enviar(self, destinatario: str, mensaje: str):
        pass

class NotificadorConsola(Notificador):
    def enviar(self, destinatario, mensaje):
        print(f"[correo a {destinatario}] {mensaje}")

class Asignacion:
    def __init__(self, docente: Docente, materia: Materia, curso: Curso,
                 horario: Horario, espacio: EspacioEstudio, id: str = None):
        if not isinstance(docente, Docente):
            raise ValueError("Debe asignar un docente")
        if not espacio.admite(materia):
            raise ValueError("El espacio no es adecuado para la materia (requiere laboratorio)")
        self.id = id or uuid.uuid4().hex[:8]
        self.docente = docente
        self.materia = materia
        self.curso = curso
        self.horario = horario
        self.espacio = espacio

class ReglaAsignacion(ABC):
    @abstractmethod
    def validar(self, nueva, existentes):
        """Lanza ValueError si la asignacion nueva no es valida."""

class MateriaDeLaCarrera(ReglaAsignacion):
    def validar(self, nueva, existentes):
        if nueva.materia.carrera is not nueva.curso.carrera:
            raise ValueError("La materia no pertenece a la carrera del curso")

class MateriaDelNivel(ReglaAsignacion):
    def validar(self, nueva, existentes):
        if nueva.materia.nivel != nueva.curso.semestre:
            raise ValueError(f"La materia es de {nueva.materia.nivel} nivel y el curso es de {nueva.curso.semestre}")

class DuracionDeSesion(ReglaAsignacion):
    def validar(self, nueva, existentes):
        if nueva.horario.duracion() not in (2, 3):
            raise ValueError("Cada sesion de una materia debe durar 2 o 3 horas")

class HorasSemanalesDeMateria(ReglaAsignacion):
    """La materia no puede pasar de sus horas semanales en un curso, ni dejar un resto de 1 hora."""
    def validar(self, nueva, existentes):
        ya = sum(a.horario.duracion() for a in existentes
                 if a.curso is nueva.curso and a.materia is nueva.materia)
        total = ya + nueva.horario.duracion()
        limite = nueva.materia.horas_semana
        if total > limite:
            raise ValueError(f"La materia solo tiene {limite} horas por semana y con esta sesion serian {total}")
        if limite - total == 1:
            raise ValueError("Esta sesion dejaria 1 sola hora pendiente; las sesiones deben ser de 2 o 3 horas")

class UnSoloTurnoPorCurso(ReglaAsignacion):
    def validar(self, nueva, existentes):
        for a in existentes:
            if a.curso is nueva.curso and a.horario.turno() != nueva.horario.turno():
                raise ValueError(f"El curso ya tiene clases en horario {a.horario.turno().lower()}; "
                                 "todo el horario de un curso debe ser de un solo turno")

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

class ObservadorAsignaciones(ABC):
    @abstractmethod
    def asignacion_creada(self, asignacion):
        pass


class NotificarDocente(ObservadorAsignaciones):
    def __init__(self, notificador: Notificador):
        self._notificador = notificador

    def asignacion_creada(self, a):
        self._notificador.enviar(
            a.docente.correo,
            f"Se le asigno {a.materia.nombre} en {a.espacio.descripcion()} "
            f"({a.horario.dia} {a.horario.hora_inicio}:00 a {a.horario.hora_fin}:00)")


class ServicioAsignaciones:
    def __init__(self, notificador: Notificador, reglas=None, observadores=None):
        self.__reglas = list(reglas) if reglas is not None else [
            MateriaDeLaCarrera(), MateriaDelNivel(), DuracionDeSesion(), UnSoloTurnoPorCurso(),
            HorasSemanalesDeMateria(), SinCruceDeEspacio(), SinCruceDeDocente(), SinCruceDeCurso()]
        self.__observadores = list(observadores or [NotificarDocente(notificador)])
        self.asignaciones = []

    def suscribir(self, observador: ObservadorAsignaciones):
        self.__observadores.append(observador)

    def validar_con(self, nueva, existentes):
        """Valida contra una lista dada (la usa el generador para probar sin tocar lo guardado)."""
        for regla in self.__reglas:
            regla.validar(nueva, existentes)

    def validar(self, nueva, ignorar=None):
        self.validar_con(nueva, [a for a in self.asignaciones if a is not ignorar])

    def agregar(self, nueva):
        """Guarda una asignacion ya validada y avisa al docente."""
        self.asignaciones.append(nueva)
        for observador in self.__observadores:
            observador.asignacion_creada(nueva)
        return nueva

    def asignar(self, docente, materia, curso, horario, espacio):
        nueva = Asignacion(docente, materia, curso, horario, espacio)
        self.validar(nueva)
        return self.agregar(nueva)

    def eliminar(self, id):
        for a in self.asignaciones:
            if a.id == id:
                self.asignaciones.remove(a)
                return a
        return None

