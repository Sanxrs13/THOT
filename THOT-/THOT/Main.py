"""
Interfaz de consola de THOT.

Usa EXACTAMENTE el mismo Sistema que la web (mismo datos.json, mismas reglas): solo cambia la
forma de pedir los datos. La entrada y la salida se inyectan (por defecto input y print), asi
la consola se puede probar sin teclado.

    python Main.py
"""
import os

from composicion import crear_sistema
from modelo import FabricaEspacios, FabricaUsuarios
from repositorio import NoEncontrado
from vistas import vista

RUTA_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos.json")


class ConsolaTHOT:
    def __init__(self, sistema, entrada=input, salida=print):
        self.sistema = sistema
        self._entrada = entrada
        self._salida = salida

                                                                                         
    def leer(self, mensaje):
        return self._entrada(mensaje).strip()

    def leer_entero(self, mensaje):
        while True:
            try:
                return int(self.leer(mensaje))
            except ValueError:
                self._salida("  Debe ingresar un numero entero.")

    def leer_si_no(self, mensaje):
        while True:
            valor = self.leer(mensaje + " (s/n): ").lower()
            if valor in ("s", "si"):
                return True
            if valor in ("n", "no"):
                return False
            self._salida("  Responda s o n.")

    def elegir(self, lista, titulo, describir):
        lista = list(lista)
        if not lista:
            self._salida(f"  No hay {titulo} registrados todavia.")
            return None
        self._salida(f"\n  {titulo}:")
        for i, item in enumerate(lista, start=1):
            self._salida(f"    {i}. {describir(item)}")
        while True:
            n = self.leer_entero("  Elija el numero: ")
            if 1 <= n <= len(lista):
                return lista[n - 1]
            self._salida("  Numero fuera de rango.")

    def ok(self, mensaje):
        self._salida(f"\n  [OK] {mensaje}")

    def error(self, e):
        self._salida(f"\n  [ERROR] {e}")

                                                                                      
    @staticmethod
    def d_usuario(u):
        return f"{u} - {u.correo}"

    @staticmethod
    def d_materia(m):
        lab = "usa laboratorio" if m.requiere_laboratorio() else "sin laboratorio"
        return f"{m.nombre} (codigo {m.codigo}, {m.carrera.nombre}, {lab})"

    @staticmethod
    def d_asignacion(a):
        return (f"{a.docente.nombre} | {a.materia.nombre} | {a.curso.semestre} {a.curso.paralelo} | "
                f"{a.horario.dia} {a.horario.hora_inicio}:00-{a.horario.hora_fin}:00 | {a.espacio.descripcion()}")

                                                                                 
    def registrar_usuario(self):
        self._salida("\nRegistrar usuario")
        rol = self.elegir(FabricaUsuarios.roles(), "Roles", str)
        carrera = self.elegir(self.sistema.carreras, "Carreras", lambda c: f"{c.nombre} ({c.codigo})")
        if rol is None or carrera is None:
            return
        u = self.sistema.crear_usuario({
            "rol": rol, "carreraCodigo": carrera.codigo, "cedula": self.leer("Cedula (10 digitos): "),
            "nombre": self.leer("Nombre: "), "contrasena": self.leer("Contrasena (minimo 6): "),
            "nivel": self.leer("Nivel (ej. Tercero): ")})
        self.ok(f"Usuario registrado: {self.d_usuario(u)}")

    def registrar_espacio(self):
        self._salida("\n--- Registrar espacio de estudio ---")
        tipo = self.elegir(FabricaEspacios.tipos(), "Tipos de espacio", str)
        if tipo is None:
            return
        d = {"tipo": tipo, "codigoEdificio": self.leer("Codigo del edificio: "),
             "capacidad": self.leer_entero("Capacidad (minimo 30): "),
             "codigoAula": self.leer_entero("Codigo del aula (3 digitos): ")}
        if tipo == "Laboratorio":
            d["numeroMaquinas"] = self.leer_entero("Numero de maquinas: ")
        e = self.sistema.crear_espacio(d)
        self.ok(f"Espacio registrado: {e.descripcion()}")

    def registrar_materia(self):
        self._salida("\n--- Registrar materia ---")
        carrera = self.elegir(self.sistema.carreras, "Carreras", lambda c: f"{c.nombre} ({c.codigo})")
        if carrera is None:
            return
        m = self.sistema.crear_materia({
            "nombre": self.leer("Nombre: "), "codigo": self.leer("Codigo: "),
            "creditos": self.leer_entero("Creditos (1 a 20): "), "carreraCodigo": carrera.codigo,
            "usarLab": self.leer_si_no("Usa laboratorio?")})
        self.ok(f"Materia registrada: {self.d_materia(m)}")

    def crear_asignacion(self):
        self._salida("\n--- Crear asignacion ---")
        docente = self.elegir(self.sistema.docentes(), "Docentes", self.d_usuario)
        if not docente:
            return
        materia = self.elegir(self.sistema.materias, "Materias", self.d_materia)
        if not materia:
            return
        espacio = self.elegir(self.sistema.espacios, "Espacios", lambda e: e.descripcion())
        if not espacio:
            return
        a = self.sistema.crear_asignacion({
            "docenteCedula": docente.cedula, "materiaCodigo": materia.codigo, "espacioId": espacio.id,
            "periodo": self.leer("Periodo (ej. 2026-1): "), "paralelo": self.leer("Paralelo: "),
            "semestre": self.leer("Semestre: "), "dia": self.leer("Dia (ej. Lunes): "),
            "horaInicio": self.leer_entero("Hora de inicio (desde 7): "),
            "horaFin": self.leer_entero("Hora de fin (hasta 19): ")})
        self.ok(f"Asignacion creada: {self.d_asignacion(a)}")

    def eliminar_asignacion(self):
        a = self.elegir(self.sistema.listar_asignaciones(), "Asignaciones", self.d_asignacion)
        if a:
            self.sistema.eliminar_asignacion(a.id)
            self.ok("Asignacion eliminada.")

    def mostrar_lista(self, titulo, lista, describir):
        lista = list(lista)
        self._salida(f"\n{titulo} ({len(lista)})")
        if not lista:
            self._salida("  (vacio)")
        for i, item in enumerate(lista, start=1):
            self._salida(f"  {i}. {describir(item)}")

    def ver_todo(self):
        s = self.sistema
        self._salida("\n ESTADO ACTUAL ")
        self.mostrar_lista("FACULTADES", s.facultades, lambda f: vista(f)["nombre"])
        self.mostrar_lista("CARRERAS", s.carreras, lambda c: f"{c.nombre} ({c.facultad.codigo})")
        self.mostrar_lista("USUARIOS", s.usuarios, self.d_usuario)
        self.mostrar_lista("ESPACIOS", s.espacios, lambda e: e.descripcion())
        self.mostrar_lista("MATERIAS", s.materias, self.d_materia)
        self.mostrar_lista("ASIGNACIONES", s.listar_asignaciones(), self.d_asignacion)

    def iniciar_sesion(self):
        self._salida("\n Iniciar sesion ")
        ident = self.leer("Cedula o correo: ")
        clave = self.leer("Contrasena: ")
        u = self.sistema.autenticador.autenticar(list(self.sistema.usuarios), ident, clave)
        if u:
            self.ok(f"Bienvenido {u}")
        else:
            self.error("Usuario o contrasena incorrectos.")

    def cargar_ejemplo(self):
        self.sistema.cargar_ejemplo()
        self.ok("Datos de ejemplo cargados (contrasena de todos: Thot2026).")

    def borrar_datos(self):
        if self.leer_si_no("Seguro que desea borrar TODOS los datos (memoria y json)?"):
            self.sistema.borrar_todo()
            self.ok("Todos los datos fueron borrados.")

                                                                                        
    MENU = """
=============== SISTEMA DE ESPACIOS DE ESTUDIO ===============
  1. Registrar usuario
  2. Registrar espacio (aula / laboratorio)
  3. Registrar materia
  4. Crear asignacion
  5. Eliminar asignacion
  6. Ver todo
  7. Iniciar sesion
  8. Cargar datos de ejemplo
  9. Borrar todos los datos
  0. Salir
==============================================================="""

    def iniciar(self):
        try:
            if not self.sistema.cargar():
                self._salida("  (No hay datos guardados, se empieza vacio. Use la opcion 8 para cargar ejemplos.)")
        except ValueError as e:
            self.error(f"No se pudo leer datos.json: {e}")
            return
        acciones = {"1": self.registrar_usuario, "2": self.registrar_espacio, "3": self.registrar_materia,
                    "4": self.crear_asignacion, "5": self.eliminar_asignacion, "6": self.ver_todo,
                    "7": self.iniciar_sesion, "8": self.cargar_ejemplo, "9": self.borrar_datos}
        while True:
            self._salida(self.MENU)
            try:
                opcion = self.leer("Opcion: ")
            except EOFError:
                break
            if opcion == "0":
                self._salida("Hasta luego.")
                break
            accion = acciones.get(opcion)
            if accion is None:
                self._salida("  Opcion no valida.")
                continue
            try:
                accion()                                                            
            except (ValueError, NoEncontrado, OSError) as e:
                self.error(e)


if __name__ == "__main__":
    ConsolaTHOT(crear_sistema(RUTA_JSON)).iniciar()
