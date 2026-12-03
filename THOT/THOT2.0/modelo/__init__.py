"""Modelo de dominio de THOT (sin web, sin consola, sin archivos)."""
from .utilidades import (NIVELES, DOMINIO_CORREO, PARALELOS, DIAS, subclases_concretas, clase_concreta,
                         normalizar_nivel, buscar, entero, texto, sin_tilde)
from .base import Entidad
from .seguridad import (Hasheador, HasheadorPBKDF2, HASHEADOR_POR_DEFECTO, crear_hash, verificar_hash,
                        Autenticador, ServicioAutenticacion)
from .academico import Facultad, Carrera, Materia, Curso, Horario
from .usuarios import (Usuario, Estudiante, Docente, Director, Presidente, Administrador, FabricaUsuarios)
from .espacios import EspacioEstudio, Aula, Laboratorio, FabricaEspacios
from .asignaciones import (Notificador, NotificadorConsola, NotificadorConRegistro, Asignacion,
                           ReglaAsignacion, MateriaDeLaCarrera, SinCruceDeEspacio, SinCruceDeDocente,
                           SinCruceDeCurso, FiltroAsignacion, PorFacultad, PorCarrera, PorPeriodo,
                           PorSemestre, PorParalelo, PorDocente, construir_filtros,
                           ObservadorAsignaciones, NotificarDocente, ServicioAsignaciones)
