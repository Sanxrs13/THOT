"""
Logica del sistema THOT (sin nada de web ni de consola).
Servidor.py y Main.py solo traducen peticiones / opciones de menu a llamadas de esta clase.

[Estructural: Facade] Sistema es la unica puerta de entrada al dominio. Cada tarea concreta
la hace una clase pequena: Repositorio (guardar/buscar), vistas (formato JSON),
datos_ejemplo (arranque), AlmacenJSON (persistencia) y ServicioAsignaciones (reglas).
"""
import threading

from datos_ejemplo import datos_de_ejemplo
from modelo import (Carrera, Curso, Docente, Facultad, FabricaEspacios, FabricaUsuarios, Horario,
                    Materia, construir_filtros, entero, texto)
from repositorio import NoEncontrado, Repositorio                                                     

_entero, _texto = entero, texto                                                   


class Sistema:
    def __init__(self, servicio, autenticador, lector, escritor):
        self.servicio = servicio
        self.autenticador = autenticador
        self.lector = lector
        self.escritor = escritor
        self.cerrojo = threading.RLock()                                                     
        self.facultades = Repositorio("Facultad", "codigo")
        self.carreras = Repositorio("Carrera", "codigo")
        self.usuarios = Repositorio("Usuario", "cedula")
        self.espacios = Repositorio("Espacio", "id")
        self.materias = Repositorio("Materia", "codigo")
        self.cursos = Repositorio("Curso")
        self.horarios = Repositorio("Horario")

                                                                                     
    def _repositorios(self):
        return {"facultades": self.facultades, "carreras": self.carreras, "usuarios": self.usuarios,
                "espacios": self.espacios, "materias": self.materias, "cursos": self.cursos,
                "horarios": self.horarios}

    def _datos(self):
        datos = {nombre: repo.lista() for nombre, repo in self._repositorios().items()}
        datos["asignaciones"] = list(self.servicio.asignaciones)
        return datos

    def guardar(self):
        self.escritor.guardar(self._datos())

    def _reemplazar_todo(self, datos):
        for nombre, repo in self._repositorios().items():
            repo.reemplazar(datos[nombre])
        self.servicio.reemplazar(datos["asignaciones"])

    def cargar(self):
        """True si habia datos guardados, False si el archivo no existe. ValueError si esta danado."""
        datos = self.lector.cargar()
        if datos is None:
            return False
        self._reemplazar_todo(datos)
        return True

    def borrar_todo(self):
        """Vacia la memoria y borra el archivo guardado."""
        with self.cerrojo:
            self._reemplazar_todo({**{n: [] for n in self._repositorios()}, "asignaciones": []})
            self.escritor.borrar()

                                                                                  
    def facultad(self, codigo):
        return self.facultades.buscar(codigo)

    def carrera(self, codigo):
        return self.carreras.buscar(codigo)

    def usuario(self, cedula):
        return self.usuarios.buscar(cedula)

    def materia(self, codigo):
        return self.materias.buscar(codigo)

    def espacio(self, id):
        return self.espacios.buscar(id)

                                                                                   
    def crear_facultad(self, d):
        with self.cerrojo:
            f = Facultad(_texto(d, "nombre"), _texto(d, "codigo"))
            if not self.facultades.disponible(f.codigo):
                raise ValueError("Ya existe una facultad con ese codigo")
            self.facultades.agregar(f)
            self.guardar()
            return f

    def editar_facultad(self, codigo, d):
        with self.cerrojo:
            actual = self.facultad(codigo)
            nueva = Facultad(_texto(d, "nombre"), _texto(d, "codigo"))
            if not self.facultades.disponible(nueva.codigo, actual):
                raise ValueError("Ya existe una facultad con ese codigo")
            actual.actualizar(nueva.nombre, nueva.codigo)
            self.guardar()
            return actual

    def eliminar_facultad(self, codigo):
        with self.cerrojo:
            f = self.facultad(codigo)
            if any(c.facultad is f for c in self.carreras):
                raise ValueError("No se puede eliminar: la facultad tiene carreras asociadas")
            self.facultades.quitar(f)
            self.guardar()

                                                                                 
    def crear_carrera(self, d):
        with self.cerrojo:
            fac = self.facultad(_texto(d, "facultadCodigo"))
            c = Carrera(_texto(d, "nombre"), _texto(d, "codigo"), fac)
            if not self.carreras.disponible(c.codigo):
                raise ValueError("Ya existe una carrera con ese codigo")
            self.carreras.agregar(c)
            self.guardar()
            return c

    def editar_carrera(self, codigo, d):
        with self.cerrojo:
            actual = self.carrera(codigo)
            fac = self.facultad(_texto(d, "facultadCodigo"))
            nueva = Carrera(_texto(d, "nombre"), _texto(d, "codigo"), fac)
            if not self.carreras.disponible(nueva.codigo, actual):
                raise ValueError("Ya existe una carrera con ese codigo")
            actual.actualizar(nueva.nombre, nueva.codigo, nueva.facultad)
            self.guardar()
            return actual

    def eliminar_carrera(self, codigo):
        with self.cerrojo:
            c = self.carrera(codigo)
            if any(u.carrera is c for u in self.usuarios) or any(m.carrera is c for m in self.materias) \
                    or any(x.carrera is c for x in self.cursos):
                raise ValueError("No se puede eliminar: la carrera tiene usuarios, materias o cursos asociados")
            self.carreras.quitar(c)
            self.guardar()

                                                                                 
    def crear_usuario(self, d):
        with self.cerrojo:
            clase = FabricaUsuarios.clase_de(_texto(d, "rol"))
            carrera = self.carrera(_texto(d, "carreraCodigo"))
            u = clase(_texto(d, "cedula"), _texto(d, "nombre"), _texto(d, "contrasena"),
                      _texto(d, "nivel"), carrera)
            if not self.usuarios.disponible(u.cedula):
                raise ValueError("Ya existe un usuario con esa cedula")
            self.usuarios.agregar(u)
            self.guardar()
            return u

    def editar_usuario(self, cedula, d):
        with self.cerrojo:
            viejo = self.usuario(cedula)
            clase = FabricaUsuarios.clase_de(_texto(d, "rol"))
            carrera = self.carrera(_texto(d, "carreraCodigo"))
            contrasena = _texto(d, "contrasena")
                                                                    
            nuevo = clase(_texto(d, "cedula"), _texto(d, "nombre"), contrasena, _texto(d, "nivel"), carrera,
                          clave_hash=None if contrasena.strip() else viejo.clave_hash)
            if not self.usuarios.disponible(nuevo.cedula, viejo):
                raise ValueError("Ya existe un usuario con esa cedula")
            asignadas = [a for a in self.servicio.asignaciones if a.docente is viejo]
            if asignadas and not isinstance(nuevo, Docente):
                raise ValueError("No se puede cambiar el rol: el docente tiene materias asignadas")
            self.usuarios.reemplazar_elemento(viejo, nuevo)
            for a in asignadas:
                a.reasignar_docente(nuevo)
            self.guardar()
            return nuevo

    def eliminar_usuario(self, cedula):
        with self.cerrojo:
            u = self.usuario(cedula)
            if any(a.docente is u for a in self.servicio.asignaciones):
                raise ValueError("No se puede eliminar: el docente tiene materias asignadas")
            self.usuarios.quitar(u)
            self.guardar()

    def docentes(self):
        return [u for u in self.usuarios if u.es_docente()]

                                                                                 
    def _armar_materia(self, d):
        carrera = self.carrera(_texto(d, "carreraCodigo"))
        usar_lab = d.get("usarLab", False)
        if not isinstance(usar_lab, bool):
            raise ValueError("Valor de laboratorio no valido")
        return Materia(_texto(d, "nombre"), _texto(d, "codigo"), _entero(d.get("creditos"), "Los creditos"),
                       carrera, usar_lab)

    def crear_materia(self, d):
        with self.cerrojo:
            m = self._armar_materia(d)
            if not self.materias.disponible(m.codigo):
                raise ValueError("Ya existe una materia con ese codigo")
            self.materias.agregar(m)
            self.guardar()
            return m

    def editar_materia(self, codigo, d):
        with self.cerrojo:
            actual = self.materia(codigo)
            nueva = self._armar_materia(d)
            if not self.materias.disponible(nueva.codigo, actual):
                raise ValueError("Ya existe una materia con ese codigo")
            usada = [a for a in self.servicio.asignaciones if a.materia is actual]
            if usada and (nueva.carrera is not actual.carrera or (nueva.usar_lab and not actual.usar_lab)):
                raise ValueError("No se puede cambiar la carrera ni exigir laboratorio: la materia ya esta asignada")
            actual.actualizar(nueva.nombre, nueva.codigo, nueva.creditos, nueva.carrera, nueva.usar_lab)
            self.guardar()
            return actual

    def eliminar_materia(self, codigo):
        with self.cerrojo:
            m = self.materia(codigo)
            if any(a.materia is m for a in self.servicio.asignaciones):
                raise ValueError("No se puede eliminar: la materia esta asignada en algun horario")
            self.materias.quitar(m)
            self.guardar()

                                                                                                        
    def _armar_espacio(self, d):
        tipo = _texto(d, "tipo")
        edificio = _texto(d, "codigoEdificio")
        capacidad = _entero(d.get("capacidad"), "La capacidad")
        aula = _entero(d.get("codigoAula"), "El codigo del aula")
        return FabricaEspacios.crear(tipo, edificio, capacidad, aula, d)                       

    def crear_espacio(self, d):
        with self.cerrojo:
            e = self._armar_espacio(d)
            if not self.espacios.disponible(e.id):
                raise ValueError("Ya existe un espacio con ese edificio y codigo de aula")
            self.espacios.agregar(e)
            self.guardar()
            return e

    def editar_espacio(self, id, d):
        with self.cerrojo:
            viejo = self.espacio(id)
            nuevo = self._armar_espacio(d)
            if not self.espacios.disponible(nuevo.id, viejo):
                raise ValueError("Ya existe un espacio con ese edificio y codigo de aula")
            usadas = [a for a in self.servicio.asignaciones if a.espacio is viejo]
            for a in usadas:
                if not nuevo.admite(a.materia):
                    raise ValueError("No se puede cambiar: el espacio tiene materias que requieren laboratorio")
            self.espacios.reemplazar_elemento(viejo, nuevo)
            for a in usadas:
                a.reasignar_espacio(nuevo)
            self.guardar()
            return nuevo

    def eliminar_espacio(self, id):
        with self.cerrojo:
            e = self.espacio(id)
            if any(a.espacio is e for a in self.servicio.asignaciones):
                raise ValueError("No se puede eliminar: el espacio esta usado en algun horario")
            self.espacios.quitar(e)
            self.guardar()

                                                                                     
    def crear_asignacion(self, d):
        with self.cerrojo:
            docente = self.usuario(_texto(d, "docenteCedula"))
            materia = self.materia(_texto(d, "materiaCodigo"))
            espacio = self.espacio(_texto(d, "espacioId"))
            periodo = _texto(d, "periodo")
                                                                                                              
            curso_n = Curso(materia.carrera, _texto(d, "paralelo"), _texto(d, "semestre"), periodo)
            horario_n = Horario(periodo, _texto(d, "dia"), _entero(d.get("horaInicio"), "La hora de inicio"),
                                _entero(d.get("horaFin"), "La hora de fin"))
            curso = next((c for c in self.cursos if c.clave() == curso_n.clave()), curso_n)
            horario = next((h for h in self.horarios if h.clave() == horario_n.clave()), horario_n)
            a = self.servicio.asignar(docente, materia, curso, horario, espacio)                      
            if curso not in self.cursos:
                self.cursos.agregar(curso)
            if horario not in self.horarios:
                self.horarios.agregar(horario)
            self.guardar()
            return a

    def eliminar_asignacion(self, id_asignacion):
        with self.cerrojo:
            a = self.servicio.eliminar(id_asignacion)
            if a is None:
                raise NoEncontrado("Asignacion no encontrada")
            usados_c = {id(x.curso) for x in self.servicio.asignaciones}
            usados_h = {id(x.horario) for x in self.servicio.asignaciones}
            self.cursos.reemplazar([c for c in self.cursos if id(c) in usados_c])
            self.horarios.reemplazar([h for h in self.horarios if id(h) in usados_h])
            self.guardar()

    def listar_asignaciones(self, facultad="", carrera="", periodo="", semestre="", paralelo="", docente=""):
        filtros = construir_filtros(facultad, carrera, periodo, semestre, paralelo, docente)
        return self.servicio.listar(filtros)

                                                                                                           
    def cargar_ejemplo(self, clave="Thot2026"):
        with self.cerrojo:
            self._reemplazar_todo(datos_de_ejemplo(clave))
            self.guardar()
