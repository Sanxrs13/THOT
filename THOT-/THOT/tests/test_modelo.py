"""Pruebas del modelo: encapsulamiento, herencia, polimorfismo, fabricas y sobrecarga."""
import unittest

from modelo import (Administrador, Aula, Carrera, Director, Docente, Estudiante, Facultad,
                    FabricaEspacios, FabricaUsuarios, Hasheador, Horario, Laboratorio, Materia,
                    Presidente, Usuario, EspacioEstudio)
from vistas import vista


class HasheadorFalso(Hasheador):
    """Rapido y predecible: sirve para probar Usuario sin PBKDF2 (inyeccion de dependencias)."""
    def crear(self, contrasena):
        return "falso:" + contrasena

    def verificar(self, contrasena, guardado):
        return guardado == "falso:" + contrasena


class Base(unittest.TestCase):
    def setUp(self):
        self.fac = Facultad("Ingenieria", "FING")
        self.car = Carrera("Software", "ISW", self.fac)


class TestAbstraccionYHerencia(Base):
    def test_clases_abstractas_no_se_instancian(self):
        with self.assertRaises(TypeError):
            Usuario("1300000001", "X", "123456", "Primero", self.car)
        with self.assertRaises(TypeError):
            EspacioEstudio("A", 40)

    def test_roles_polimorficos(self):
        roles = {c.__name__: c("1300000001", "N", "123456", "Primero", self.car).rol()
                 for c in (Estudiante, Docente, Director, Presidente, Administrador)}
        self.assertEqual(roles["Docente"], "docente")
        self.assertEqual(roles["Administrador"], "administrador (director y presidente)")

    def test_herencia_multiple_administrador(self):
        a = Administrador("1300000001", "N", "123456", "Primero", self.car)
        self.assertIsInstance(a, Director)
        self.assertIsInstance(a, Presidente)

    def test_es_docente_polimorfico(self):
        d = Docente("1300000001", "N", "123456", "Primero", self.car)
        e = Estudiante("1300000002", "N", "123456", "Primero", self.car)
        self.assertTrue(d.es_docente())
        self.assertFalse(e.es_docente())

    def test_laboratorio_es_un_aula(self):
        lab = Laboratorio("B", 40, 201, 25)
        self.assertIsInstance(lab, Aula)
        self.assertEqual(lab.tipo, "Laboratorio")


class TestEncapsulamiento(Base):
    def test_atributos_de_solo_lectura(self):
        for obj, attr in [(self.fac, "nombre"), (self.car, "facultad"), (Aula("A", 40, 101), "capacidad"),
                          (Horario("2026-1", "Lunes", 8, 10), "dia")]:
            with self.assertRaises(AttributeError):
                setattr(obj, attr, "otro")

    def test_clave_hash_solo_lectura_y_sin_texto_plano(self):
        u = Estudiante("1300000001", "N", "secreto1", "Primero", self.car)
        with self.assertRaises(AttributeError):
            u.clave_hash = "x"
        self.assertNotIn("secreto1", u.clave_hash)
        self.assertTrue(u.validar_contrasena("secreto1"))
        self.assertFalse(u.validar_contrasena("otra"))

    def test_actualizar_es_atomico(self):
        with self.assertRaises(ValueError):
            self.fac.actualizar("Nuevo nombre", "   ")                               
        self.assertEqual((self.fac.nombre, self.fac.codigo), ("Ingenieria", "FING"))               

    def test_validaciones_del_constructor(self):
        with self.assertRaises(ValueError):
            Aula("A", 10, 101)                                                 
        with self.assertRaises(ValueError):
            Aula("A", 40, 99)                                                     
        with self.assertRaises(ValueError):
            Laboratorio("B", 40, 201, 5)                                       
        with self.assertRaises(ValueError):
            Materia("M", "M1", 25, self.car)                                            
        with self.assertRaises(ValueError):
            Horario("2026-1", "Lunes", 6, 8)                                   


class TestDependencias(Base):
    def test_hasheador_inyectado(self):
        u = Estudiante("1300000001", "N", "123456", "Primero", self.car, hasheador=HasheadorFalso())
        self.assertEqual(u.clave_hash, "falso:123456")
        self.assertTrue(u.validar_contrasena("123456"))


class TestFabricas(Base):
    def test_fabrica_usuarios(self):
        u = FabricaUsuarios.crear("Docente", "1300000001", "N", "123456", "Primero", self.car)
        self.assertIsInstance(u, Docente)
        with self.assertRaises(ValueError):
            FabricaUsuarios.crear("Rey", "1300000001", "N", "123456", "Primero", self.car)

    def test_fabrica_espacios(self):
        e = FabricaEspacios.crear("Laboratorio", "B", 40, 201, {"numeroMaquinas": 25})
        self.assertIsInstance(e, Laboratorio)
        with self.assertRaises(ValueError):
            FabricaEspacios.crear("Cancha", "B", 40, 201, {})

    def test_nuevo_tipo_se_registra_solo(self):
        class Auditorio(Aula):                                                                
            pass
        self.assertIn("Auditorio", FabricaEspacios.tipos())


class TestSobrecarga(Base):
    def test_constructor_alternativo(self):
        h = Horario.desde_texto("2026-1", "Lunes", "08:00-10:00")
        self.assertEqual((h.hora_inicio, h.hora_fin, h.duracion()), (8, 10, 2))
        with self.assertRaises(ValueError):
            Horario.desde_texto("2026-1", "Lunes", "ocho a diez")

    def test_singledispatch_elige_la_vista_por_tipo(self):
        self.assertEqual(vista(self.fac), {"nombre": "Ingenieria", "codigo": "FING"})
        self.assertEqual(vista(Aula("A", 40, 101))["numeroMaquinas"], None)
        self.assertEqual(vista(Laboratorio("B", 40, 201, 25))["numeroMaquinas"], 25)
        with self.assertRaises(TypeError):
            vista(42)


if __name__ == "__main__":
    unittest.main()
