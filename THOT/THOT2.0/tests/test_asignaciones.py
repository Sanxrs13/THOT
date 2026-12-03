"""Pruebas de reglas, observadores, decorator y filtros (con dependencias falsas inyectadas)."""
import unittest

from modelo import (Aula, Carrera, Curso, Docente, Facultad, Horario, Laboratorio, Materia,
                    NotificadorConRegistro, NotificadorConsola, ObservadorAsignaciones, ReglaAsignacion,
                    ServicioAsignaciones, construir_filtros)


class NotificadorFalso:
    pass


class TestServicio(unittest.TestCase):
    def setUp(self):
        fac = Facultad("Ingenieria", "FING")
        self.car = Carrera("Software", "ISW", fac)
        self.doc = Docente("1300000001", "Luis", "123456", "Primero", self.car)
        self.doc2 = Docente("1300000002", "Marta", "123456", "Primero", self.car)
        self.mat = Materia("Redes", "RED", 3, self.car, False)
        self.mat_lab = Materia("Programacion", "PRG", 4, self.car, True)
        self.aula, self.aula2 = Aula("A", 40, 101), Aula("A", 40, 102)
        self.lab = Laboratorio("B", 40, 201, 25)
        self.curso = Curso(self.car, "A", "Primero", "2026-1")
        self.lun8 = Horario("2026-1", "Lunes", 8, 10)
        self.notif = NotificadorConRegistro(NotificadorConsola())
        self.srv = ServicioAsignaciones(self.notif)

    def test_asignar_notifica_al_docente(self):
        self.srv.asignar(self.doc, self.mat, self.curso, self.lun8, self.aula)
        self.assertEqual(len(self.notif.enviados), 1)
        self.assertEqual(self.notif.enviados[0][0], "1300000001@uleam.com")

    def test_cruces_de_horario(self):
        self.srv.asignar(self.doc, self.mat, self.curso, self.lun8, self.aula)
        solapa = Horario("2026-1", "Lunes", 9, 11)
        otro_curso = Curso(self.car, "B", "Primero", "2026-1")
        with self.assertRaisesRegex(ValueError, "espacio"):
            self.srv.asignar(self.doc2, self.mat, otro_curso, solapa, self.aula)
        with self.assertRaisesRegex(ValueError, "docente"):
            self.srv.asignar(self.doc, self.mat, otro_curso, solapa, self.aula2)
        with self.assertRaisesRegex(ValueError, "curso"):
            self.srv.asignar(self.doc2, self.mat, self.curso, solapa, self.aula2)

    def test_laboratorio_requerido(self):
        with self.assertRaisesRegex(ValueError, "laboratorio"):
            self.srv.asignar(self.doc, self.mat_lab, self.curso, self.lun8, self.aula)
        self.srv.asignar(self.doc, self.mat_lab, self.curso, self.lun8, self.lab)

    def test_lista_de_solo_lectura(self):
        self.srv.asignar(self.doc, self.mat, self.curso, self.lun8, self.aula)
        self.assertIsInstance(self.srv.asignaciones, tuple)
        with self.assertRaises(AttributeError):
            self.srv.asignaciones.append(None)

    def test_reglas_inyectadas(self):                                                                       
        class Prohibido(ReglaAsignacion):
            def validar(self, nueva, existentes):
                raise ValueError("prohibido")
        srv = ServicioAsignaciones(self.notif, reglas=[Prohibido()])
        with self.assertRaisesRegex(ValueError, "prohibido"):
            srv.asignar(self.doc, self.mat, self.curso, self.lun8, self.aula)

    def test_observer_extra(self):
        eventos = []

        class Contador(ObservadorAsignaciones):
            def asignacion_creada(self, a):
                eventos.append(a.id)
        self.srv.suscribir(Contador())
        a = self.srv.asignar(self.doc, self.mat, self.curso, self.lun8, self.aula)
        self.assertEqual(eventos, [a.id])

    def test_filtros_y_orden(self):
        a1 = self.srv.asignar(self.doc, self.mat, self.curso, Horario("2026-1", "Martes", 8, 9), self.aula)
        a2 = self.srv.asignar(self.doc2, self.mat, self.curso, self.lun8, self.aula2)
        self.assertEqual(self.srv.listar(), [a2, a1])                                                  
        self.assertEqual(self.srv.listar(construir_filtros(docente="1300000001")), [a1])
        self.assertEqual(self.srv.listar(construir_filtros(semestre="primero", paralelo="a")), [a2, a1])
        self.assertEqual(self.srv.listar(construir_filtros(facultad="NOPE")), [])

    def test_eliminar(self):
        a = self.srv.asignar(self.doc, self.mat, self.curso, self.lun8, self.aula)
        self.assertIs(self.srv.eliminar(a.id), a)
        self.assertIsNone(self.srv.eliminar(a.id))

    def test_reasignar_valida(self):
        a = self.srv.asignar(self.doc, self.mat_lab, self.curso, self.lun8, self.lab)
        with self.assertRaises(ValueError):
            a.reasignar_espacio(self.aula)                                                                         
        a.reasignar_docente(self.doc2)
        self.assertIs(a.docente, self.doc2)


if __name__ == "__main__":
    unittest.main()
