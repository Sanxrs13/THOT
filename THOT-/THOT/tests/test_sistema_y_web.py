"""Pruebas de Sistema (con reloj/notificador inyectados), persistencia, API Flask y consola."""
import json
import os
import tempfile
import unittest

from composicion import crear_sistema
from limitador import LimitadorIntentos
from Main import ConsolaTHOT
from modelo import NotificadorConRegistro, NotificadorConsola
from repositorio import NoEncontrado
from Servidor import crear_app


def sistema_con_ejemplo(ruta):
    notif = NotificadorConRegistro(NotificadorConsola())
    s = crear_sistema(ruta, notificador=notif)
    s.cargar_ejemplo()
    return s, notif


class TestSistema(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.tmp.name, "datos.json")

    def tearDown(self):
        self.tmp.cleanup()

    def asg(self, **extra):
        return {"docenteCedula": "1300000004", "materiaCodigo": "RED-103", "espacioId": "A-101",
                "periodo": "2026-1", "paralelo": "A", "semestre": "Primero", "dia": "Lunes",
                "horaInicio": 8, "horaFin": 10, **extra}

    def test_persistencia_ida_y_vuelta(self):
        s, _ = sistema_con_ejemplo(self.ruta)
        s.crear_asignacion(self.asg())
        s2 = crear_sistema(self.ruta, notificador=NotificadorConsola())
        self.assertTrue(s2.cargar())
        self.assertEqual(len(s2.servicio.asignaciones), 1)
        self.assertEqual(len(s2.usuarios), 6)
        self.assertTrue(s2.usuario("1300000001").validar_contrasena("Thot2026"))

    def test_crear_asignacion_notifica(self):
        s, notif = sistema_con_ejemplo(self.ruta)
        s.crear_asignacion(self.asg())
        self.assertEqual(len(notif.enviados), 1)

    def test_editar_espacio_actualiza_asignaciones(self):
        s, _ = sistema_con_ejemplo(self.ruta)
        s.crear_asignacion(self.asg())
        nuevo = s.editar_espacio("A-101", {"tipo": "Aula", "codigoEdificio": "A", "capacidad": 99, "codigoAula": 101})
        self.assertIs(s.servicio.asignaciones[0].espacio, nuevo)

    def test_no_encontrado(self):
        s, _ = sistema_con_ejemplo(self.ruta)
        with self.assertRaises(NoEncontrado):
            s.facultad("NOPE")

    def test_borrar_todo(self):
        s, _ = sistema_con_ejemplo(self.ruta)
        s.borrar_todo()
        self.assertEqual(len(s.usuarios), 0)
        self.assertFalse(os.path.exists(self.ruta))

    def test_json_danado(self):
        with open(self.ruta, "w") as f:
            f.write("{no es json")
        with self.assertRaises(ValueError):
            crear_sistema(self.ruta).cargar()


class FakeReloj:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class TestWeb(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        s, _ = sistema_con_ejemplo(os.path.join(self.tmp.name, "datos.json"))
        self.reloj = FakeReloj()
        self.app = crear_app(sistema=s, limitador=LimitadorIntentos(reloj=self.reloj))

    def tearDown(self):
        self.tmp.cleanup()

    def entrar(self, ced):
        c = self.app.test_client()
        r = c.post("/api/login", json={"usuario": ced, "contrasena": "Thot2026"})
        self.assertEqual(r.status_code, 200)
        return c

    def test_contrato_que_lee_el_javascript(self):
        c = self.entrar("1300000001")
        ses = c.get("/api/sesion").get_json()
        self.assertTrue({"nombre", "rol", "nivel", "permisos", "paginaInicial", "carreraCodigo", "facultadCodigo"} <= set(ses))
        esp = c.get("/api/espacios").get_json()
        self.assertTrue({"id", "tipo", "codigoEdificio", "capacidad", "codigoAula", "numeroMaquinas", "descripcion"} <= set(esp[0]))
        mat = c.get("/api/materias").get_json()[0]
        self.assertTrue({"usarLab", "carreraCodigo", "facultadCodigo", "creditos"} <= set(mat))

    def test_permisos(self):
        est = self.entrar("1300000005")
        self.assertEqual(est.post("/api/facultades", json={"nombre": "x", "codigo": "x"}).status_code, 403)
        self.assertEqual(self.app.test_client().get("/api/facultades").status_code, 401)

    def test_docente_ve_solo_sus_asignaciones(self):
        adm = self.entrar("1300000001")
        base = {"materiaCodigo": "RED-103", "espacioId": "A-101", "periodo": "2026-1", "paralelo": "A",
                "semestre": "Primero", "dia": "Lunes", "horaInicio": 8, "horaFin": 10}
        adm.post("/api/asignaciones", json={**base, "docenteCedula": "1300000004"})
        adm.post("/api/asignaciones", json={**base, "docenteCedula": "1300000006", "espacioId": "A-102", "dia": "Martes"})
        doc = self.entrar("1300000004")
        self.assertEqual(len(doc.get("/api/asignaciones/mias").get_json()), 1)
        self.assertEqual(len(adm.get("/api/asignaciones/mias").get_json()), 2)

    def test_bloqueo_por_intentos_con_reloj_falso(self):
        c = self.app.test_client()
        codigos = [c.post("/api/login", json={"usuario": "9999999999", "contrasena": "x"}).status_code for _ in range(6)]
        self.assertEqual(codigos, [401, 401, 401, 401, 401, 429])
        self.reloj.t += 31                                                                        
        self.assertEqual(c.post("/api/login", json={"usuario": "9999999999", "contrasena": "x"}).status_code, 401)


class TestConsola(unittest.TestCase):
    def correr(self, entradas):
        with tempfile.TemporaryDirectory() as tmp:
            s, _ = sistema_con_ejemplo(os.path.join(tmp, "datos.json"))
            it = iter(entradas)
            salida = []
            ConsolaTHOT(s, entrada=lambda m: next(it), salida=salida.append).iniciar()
            return "\n".join(map(str, salida))

    def test_login_y_salir(self):
        txt = self.correr(["7", "1300000001", "Thot2026", "0"])
        self.assertIn("Bienvenido Administrador THOT", txt)

    def test_login_incorrecto(self):
        self.assertIn("incorrectos", self.correr(["7", "1300000001", "mal", "0"]))

    def test_crear_asignacion_por_menu(self):
                                                            
        txt = self.correr(["4", "1", "3", "1", "2026-1", "A", "Primero", "Lunes", "8", "10", "6", "0"])
        self.assertIn("Asignacion creada", txt)
        self.assertIn("Redes de Computadoras", txt)

    def test_error_se_muestra_sin_romper(self):
        txt = self.correr(["4", "1", "1", "1", "2026-1", "A", "Primero", "Lunes", "8", "10", "0"])                         
        self.assertIn("[ERROR]", txt)
        self.assertIn("Hasta luego", txt)


if __name__ == "__main__":
    unittest.main()
