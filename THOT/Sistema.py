import threading

from modelo import (
    Usuario, Estudiante, Docente, DirectorFacultad, Coordinador, Administrador,
    Facultad, Carrera, Materia, Curso, Horario, Aula, Laboratorio, Asignacion,
    subclases_concretas, normalizar_nivel, normalizar_edificio, validar_codigo_carrera,
    partir_horas, NIVELES, PARALELOS, DIAS, TURNOS,
)


class NoEncontrado(Exception):
    pass


def _entero(valor, campo):
    try:
        if isinstance(valor, bool):
            raise ValueError
        return int(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{campo} debe ser un numero entero")


def _texto(d, campo, etiqueta=None):
    valor = d.get(campo, "")
    if not isinstance(valor, str):
        raise ValueError(f"{etiqueta or campo} no es valido")
    return valor


class Sistema:
    def __init__(self, servicio, autenticador, lector, escritor):
        self.servicio = servicio
        self.autenticador = autenticador
        self.lector = lector
        self.escritor = escritor
        self.cerrojo = threading.RLock()     # el servidor atiende varias peticiones a la vez
        self.facultades, self.carreras, self.usuarios = [], [], []
        self.espacios, self.materias, self.cursos, self.horarios = [], [], [], []

    # ------------------------------------------------------------------ persistencia
    def _datos(self):
        return {"facultades": self.facultades, "carreras": self.carreras,
                "usuarios": self.usuarios, "espacios": self.espacios,
                "materias": self.materias, "cursos": self.cursos,
                "horarios": self.horarios, "asignaciones": self.servicio.asignaciones}

    def guardar(self):
        self.escritor.guardar(self._datos())

    def cargar(self):
        """True si habia datos guardados, False si el archivo no existe. ValueError si esta danado."""
        datos = self.lector.cargar()
        if datos is None:
            return False
        for nombre in ("facultades", "carreras", "usuarios", "espacios", "materias", "cursos", "horarios"):
            getattr(self, nombre)[:] = datos[nombre]
        self.servicio.asignaciones[:] = datos["asignaciones"]
        return True

    # ------------------------------------------------------------------ busquedas
    @staticmethod
    def _buscar(lista, atributo, valor, nombre):
        for x in lista:
            if getattr(x, atributo) == valor:
                return x
        raise NoEncontrado(f"{nombre} no encontrado")

    def facultad(self, codigo):
        return self._buscar(self.facultades, "codigo", codigo, "Facultad")

    def carrera(self, codigo):
        return self._buscar(self.carreras, "codigo", codigo, "Carrera")

    def usuario(self, cedula):
        return self._buscar(self.usuarios, "cedula", cedula, "Usuario")

    def materia(self, codigo):
        return self._buscar(self.materias, "codigo", codigo, "Materia")

    def espacio(self, id):
        return self._buscar(self.espacios, "id", id, "Espacio")

    @staticmethod
    def _codigo_libre(lista, codigo, actual=None):
        for x in lista:
            if x is not actual and x.codigo.lower() == codigo.lower():
                return False
        return True

    # ------------------------------------------------------------------ facultades
    def crear_facultad(self, d):
        with self.cerrojo:
            f = Facultad(_texto(d, "nombre"), _texto(d, "codigo"))
            if not self._codigo_libre(self.facultades, f.codigo):
                raise ValueError("Ya existe una facultad con ese codigo")
            self.facultades.append(f)
            self.guardar()
            return f

    def editar_facultad(self, codigo, d):
        with self.cerrojo:
            actual = self.facultad(codigo)
            nueva = Facultad(_texto(d, "nombre"), _texto(d, "codigo"))
            if not self._codigo_libre(self.facultades, nueva.codigo, actual):
                raise ValueError("Ya existe una facultad con ese codigo")
            actual.nombre, actual.codigo = nueva.nombre, nueva.codigo
            self.guardar()
            return actual

    def eliminar_facultad(self, codigo):
        with self.cerrojo:
            f = self.facultad(codigo)
            if any(c.facultad is f for c in self.carreras):
                raise ValueError("No se puede eliminar: la facultad tiene carreras asociadas")
            if any(u.facultad is f for u in self.usuarios):
                raise ValueError("No se puede eliminar: la facultad tiene usuarios asociados")
            self.facultades.remove(f)
            self.guardar()

    # ------------------------------------------------------------------ carreras
    def _armar_carrera(self, d):
        fac = self.facultad(_texto(d, "facultadCodigo"))
        codigo = validar_codigo_carrera(_texto(d, "codigo"), fac)
        edificio = normalizar_edificio(_texto(d, "edificio"))
        if not edificio:
            raise ValueError("Debe ingresar el edificio de la carrera (ej. B16)")
        return Carrera(_texto(d, "nombre"), codigo, fac, edificio)

    def crear_carrera(self, d):
        with self.cerrojo:
            c = self._armar_carrera(d)
            if not self._codigo_libre(self.carreras, c.codigo):
                raise ValueError("Ya existe una carrera con ese codigo")
            self.carreras.append(c)
            self.guardar()
            return c

    def editar_carrera(self, codigo, d):
        with self.cerrojo:
            actual = self.carrera(codigo)
            nueva = self._armar_carrera(d)
            if not self._codigo_libre(self.carreras, nueva.codigo, actual):
                raise ValueError("Ya existe una carrera con ese codigo")
            actual.nombre, actual.codigo, actual.facultad = nueva.nombre, nueva.codigo, nueva.facultad
            actual.edificio = nueva.edificio
            self.guardar()
            return actual

    def eliminar_carrera(self, codigo):
        with self.cerrojo:
            c = self.carrera(codigo)
            if any(u.carrera is c for u in self.usuarios) or any(m.carrera is c for m in self.materias) \
                    or any(x.carrera is c for x in self.cursos):
                raise ValueError("No se puede eliminar: la carrera tiene usuarios, materias o cursos asociados")
            self.carreras.remove(c)
            self.guardar()

    # ------------------------------------------------------------------ usuarios
    @staticmethod
    def clase_de_rol(nombre):
        for clase in subclases_concretas(Usuario):
            if clase.__name__ == nombre:
                return clase
        raise ValueError("Rol no valido")

    def _armar_usuario(self, d, clave_hash=None):
        """Construye el usuario pidiendo solo lo que su rol necesita (facultad, carrera, nivel)."""
        clase = self.clase_de_rol(_texto(d, "rol"))
        facultad = carrera = None
        if clase.PIDE_FACULTAD:
            codigo = _texto(d, "facultadCodigo")
            if not codigo:
                raise ValueError("Debe seleccionar una facultad")
            facultad = self.facultad(codigo)
        if clase.PIDE_CARRERA:
            codigo = _texto(d, "carreraCodigo")
            if not codigo:
                raise ValueError("Debe seleccionar una carrera")
            carrera = self.carrera(codigo)
        nivel = _texto(d, "nivel") if clase.PIDE_NIVEL else None
        return clase(_texto(d, "cedula"), _texto(d, "nombre"), _texto(d, "contrasena"),
                     facultad, carrera, nivel, clave_hash=clave_hash)

    def crear_usuario(self, d):
        with self.cerrojo:
            u = self._armar_usuario(d)
            if any(x.cedula == u.cedula for x in self.usuarios):
                raise ValueError("Ya existe un usuario con esa cedula")
            self.usuarios.append(u)
            self.guardar()
            return u

    def editar_usuario(self, cedula, d):
        with self.cerrojo:
            viejo = self.usuario(cedula)
            # si no escribe contrasena nueva se conserva la anterior
            conserva = not _texto(d, "contrasena").strip()
            nuevo = self._armar_usuario(d, clave_hash=viejo.clave_hash() if conserva else None)
            if any(x is not viejo and x.cedula == nuevo.cedula for x in self.usuarios):
                raise ValueError("Ya existe un usuario con esa cedula")
            asignadas = [a for a in self.servicio.asignaciones if a.docente is viejo]
            if asignadas and not isinstance(nuevo, Docente):
                raise ValueError("No se puede cambiar el rol: el docente tiene materias asignadas")
            self.usuarios[self.usuarios.index(viejo)] = nuevo
            for a in asignadas:
                a.docente = nuevo
            self.guardar()
            return nuevo

    def eliminar_usuario(self, cedula):
        with self.cerrojo:
            u = self.usuario(cedula)
            if any(a.docente is u for a in self.servicio.asignaciones):
                raise ValueError("No se puede eliminar: el docente tiene materias asignadas")
            self.usuarios.remove(u)
            self.guardar()

    # ------------------------------------------------------------------ materias
    def _armar_materia(self, d):
        carrera = self.carrera(_texto(d, "carreraCodigo"))
        usar_lab = d.get("usarLab", False)
        if not isinstance(usar_lab, bool):
            raise ValueError("Valor de laboratorio no valido")
        return Materia(_texto(d, "nombre"), _texto(d, "codigo"), _entero(d.get("creditos"), "Los creditos"),
                       carrera, usar_lab, _texto(d, "nivel"), _entero(d.get("horasSemana"), "Las horas por semana"))

    def crear_materia(self, d):
        with self.cerrojo:
            m = self._armar_materia(d)
            if not self._codigo_libre(self.materias, m.codigo):
                raise ValueError("Ya existe una materia con ese codigo")
            self.materias.append(m)
            self.guardar()
            return m

    def editar_materia(self, codigo, d):
        with self.cerrojo:
            actual = self.materia(codigo)
            nueva = self._armar_materia(d)
            if not self._codigo_libre(self.materias, nueva.codigo, actual):
                raise ValueError("Ya existe una materia con ese codigo")
            usada = [a for a in self.servicio.asignaciones if a.materia is actual]
            if usada and (nueva.carrera is not actual.carrera or (nueva.usar_lab and not actual.usar_lab)
                          or nueva.nivel != actual.nivel or nueva.horas_semana != actual.horas_semana):
                raise ValueError("No se puede cambiar la carrera, el nivel, las horas ni exigir laboratorio: "
                                 "la materia ya esta asignada")
            actual.nombre, actual.codigo, actual.creditos = nueva.nombre, nueva.codigo, nueva.creditos
            actual.carrera, actual.usar_lab = nueva.carrera, nueva.usar_lab
            actual.nivel, actual.horas_semana = nueva.nivel, nueva.horas_semana
            self.guardar()
            return actual

    def eliminar_materia(self, codigo):
        with self.cerrojo:
            m = self.materia(codigo)
            if any(a.materia is m for a in self.servicio.asignaciones):
                raise ValueError("No se puede eliminar: la materia esta asignada en algun horario")
            self.materias.remove(m)
            self.guardar()

    # ------------------------------------------------------------------ espacios (aulas y laboratorios)
    def _armar_espacio(self, d):
        tipo = _texto(d, "tipo")
        edificio = _texto(d, "codigoEdificio")
        capacidad = _entero(d.get("capacidad"), "La capacidad")
        aula = _entero(d.get("codigoAula"), "El codigo del aula")
        if tipo == "Aula":
            return Aula(edificio, capacidad, aula)
        if tipo == "Laboratorio":
            return Laboratorio(edificio, capacidad, aula, _entero(d.get("numeroMaquinas"), "El numero de maquinas"))
        raise ValueError("Tipo de espacio no valido")

    def crear_espacio(self, d):
        with self.cerrojo:
            e = self._armar_espacio(d)
            if any(x.id.lower() == e.id.lower() for x in self.espacios):
                raise ValueError("Ya existe un espacio con ese edificio y codigo de aula")
            self.espacios.append(e)
            self.guardar()
            return e

    def editar_espacio(self, id, d):
        with self.cerrojo:
            viejo = self.espacio(id)
            nuevo = self._armar_espacio(d)
            if any(x is not viejo and x.id.lower() == nuevo.id.lower() for x in self.espacios):
                raise ValueError("Ya existe un espacio con ese edificio y codigo de aula")
            usadas = [a for a in self.servicio.asignaciones if a.espacio is viejo]
            for a in usadas:
                if not nuevo.admite(a.materia):
                    raise ValueError("No se puede cambiar: el espacio tiene materias que requieren laboratorio")
            self.espacios[self.espacios.index(viejo)] = nuevo
            for a in usadas:
                a.espacio = nuevo
            self.guardar()
            return nuevo

    def eliminar_espacio(self, id):
        with self.cerrojo:
            e = self.espacio(id)
            if any(a.espacio is e for a in self.servicio.asignaciones):
                raise ValueError("No se puede eliminar: el espacio esta usado en algun horario")
            self.espacios.remove(e)
            self.guardar()

    # ------------------------------------------------------------------ asignaciones
    def crear_asignacion(self, d):
        with self.cerrojo:
            docente = self.usuario(_texto(d, "docenteCedula"))
            materia = self.materia(_texto(d, "materiaCodigo"))
            espacio = self.espacio(_texto(d, "espacioId"))
            periodo = _texto(d, "periodo")
            # se reutilizan cursos y horarios iguales para que las reglas de cruce comparen los mismos objetos
            curso_n = Curso(materia.carrera, _texto(d, "paralelo"), _texto(d, "semestre"), periodo)
            horario_n = Horario(periodo, _texto(d, "dia"), _entero(d.get("horaInicio"), "La hora de inicio"),
                                _entero(d.get("horaFin"), "La hora de fin"))
            curso = next((c for c in self.cursos if c.clave() == curso_n.clave()), curso_n)
            horario = next((h for h in self.horarios if h.clave() == horario_n.clave()), horario_n)
            a = self.servicio.asignar(docente, materia, curso, horario, espacio)   # valida y notifica
            if curso not in self.cursos:
                self.cursos.append(curso)
            if horario not in self.horarios:
                self.horarios.append(horario)
            self.guardar()
            return a

    def eliminar_asignacion(self, id_asignacion):
        with self.cerrojo:
            a = self.servicio.eliminar(id_asignacion)
            if a is None:
                raise NoEncontrado("Asignacion no encontrada")
            usados_c = {id(x.curso) for x in self.servicio.asignaciones}
            usados_h = {id(x.horario) for x in self.servicio.asignaciones}
            self.cursos[:] = [c for c in self.cursos if id(c) in usados_c]
            self.horarios[:] = [h for h in self.horarios if id(h) in usados_h]
            self.guardar()

    # ------------------------------------------------------------------ generador de horarios
    def _espacios_de(self, carrera):
        """Aulas del edificio de la carrera. Si la carrera no tiene edificio (datos antiguos), todas."""
        if not carrera.edificio:
            return list(self.espacios)
        return [e for e in self.espacios if e.codigo_edificio.upper() == carrera.edificio]

    def generar_horario(self, d):
        """
        Arma el horario de una carrera para un periodo y turno cumpliendo las reglas:
          - cada materia reparte sus horas semanales en sesiones de 2 o 3 horas (4 -> 2+2, 5 -> 3+2),
            en dias distintos;
          - todas las clases del curso caen en un solo turno (7-13 o 13-20);
          - sin cruces de curso, de docente ni de aula (las aulas son las del edificio de la carrera).
        Cada materia se coloca completa o no se coloca (y se informa por que).
        """
        with self.cerrojo:
            carrera = self.carrera(_texto(d, "carreraCodigo"))
            periodo = _texto(d, "periodo").strip()
            if not periodo:
                raise ValueError("Debe seleccionar el periodo")
            turno = _texto(d, "turno")
            if turno not in TURNOS:
                raise ValueError("Debe seleccionar el turno (matutino o vespertino)")
            t0, t1 = TURNOS[turno]
            nivel_txt = _texto(d, "nivel").strip()
            nivel = normalizar_nivel(nivel_txt) if nivel_txt else ""
            if nivel_txt and not nivel:
                raise ValueError("Nivel no valido")
            paralelos = d.get("paralelos", [])
            if (not isinstance(paralelos, list) or not paralelos
                    or any(not isinstance(p, str) or p.strip().upper() not in PARALELOS for p in paralelos)):
                raise ValueError("Debe seleccionar al menos un paralelo valido")
            paralelos = [p for p in PARALELOS if p in {x.strip().upper() for x in paralelos}]
            reemplazar = d.get("reemplazar", False)
            if not isinstance(reemplazar, bool):
                raise ValueError("Valor de reemplazo no valido")

            # cursos a generar: (nivel, paralelo) de los niveles que tienen materias en la carrera
            niveles = [nivel] if nivel else NIVELES
            objetivos = [(n, p) for n in niveles for p in paralelos
                         if any(m.carrera is carrera and m.nivel == n for m in self.materias)]
            if not objetivos:
                raise ValueError("La carrera no tiene materias registradas para ese nivel")

            base = list(self.servicio.asignaciones)
            removidas = []
            if reemplazar:
                clave_objetivos = set(objetivos)
                removidas = [a for a in base if a.curso.carrera is carrera and a.curso.periodo == periodo
                             and (a.curso.semestre, a.curso.paralelo) in clave_objetivos]
                ids = {id(a) for a in removidas}
                base = [a for a in base if id(a) not in ids]

            espacios = self._espacios_de(carrera)
            docentes = [u for u in self.usuarios if u.tipo == "Docente"]
            horarios = {h.clave(): h for h in self.horarios}
            nuevas = []            # asignaciones que se van a crear
            pendientes = []        # materias que no se pudieron colocar

            def horario(dia, ini, fin):
                clave = (periodo, dia, ini, fin)
                if clave not in horarios:
                    horarios[clave] = Horario(periodo, dia, ini, fin)
                return horarios[clave]

            def horas_de(lista, **filtro):
                return sum(a.horario.duracion() for a in lista
                           if all(getattr(a, k) is v for k, v in filtro.items()))

            def hueco(materia, curso, docente, duracion, dias_vetados, contexto):
                """Primer dia/hora/aula libre; los dias con menos horas del curso van primero."""
                dias = sorted((x for x in DIAS if x not in dias_vetados),
                              key=lambda x: (sum(a.horario.duracion() for a in contexto
                                                 if a.curso is curso and a.horario.dia == x), DIAS.index(x)))
                aulas = sorted((e for e in espacios if e.admite(materia)),
                               key=lambda e: (e.tipo == "Laboratorio" and not materia.usar_lab, e.id))
                for dia in dias:
                    for ini in range(t0, t1 - duracion + 1):
                        h = horario(dia, ini, ini + duracion)
                        for aula in aulas:
                            try:
                                cand = Asignacion(docente, materia, curso, h, aula)
                                self.servicio.validar_con(cand, contexto)
                            except ValueError:
                                continue
                            return cand
                return None

            for n, par in objetivos:
                curso_n = Curso(carrera, par, n, periodo)
                curso = next((c for c in self.cursos if c.clave() == curso_n.clave()), curso_n)
                materias = sorted((m for m in self.materias if m.carrera is carrera and m.nivel == n),
                                  key=lambda m: (-m.horas_semana, m.nombre))
                for m in materias:
                    def fallo(motivo):
                        pendientes.append({"materiaCodigo": m.codigo, "materiaNombre": m.nombre,
                                           "semestre": n, "paralelo": par, "motivo": motivo})
                    contexto = base + nuevas
                    ya = [a for a in contexto if a.curso is curso and a.materia is m]
                    faltan = m.horas_semana - sum(a.horario.duracion() for a in ya)
                    if faltan <= 0:
                        continue                      # ya cumple sus horas
                    sesiones = partir_horas(faltan)
                    if sesiones is None:
                        fallo(f"Faltan {faltan} hora(s) y no se pueden repartir en sesiones de 2 o 3 horas")
                        continue
                    if not [e for e in espacios if e.admite(m)]:
                        donde = f"el edificio {carrera.edificio}" if carrera.edificio else "el sistema"
                        fallo(f"No hay {'laboratorios' if m.usar_lab else 'aulas'} registrados en {donde}")
                        continue
                    if ya:
                        candidatos = [ya[0].docente]
                    else:
                        if not docentes:
                            fallo("No hay docentes registrados")
                            continue
                        candidatos = sorted(docentes, key=lambda u: (
                            0 if u.facultad is carrera.facultad else 1,
                            horas_de(contexto, docente=u), u.cedula))
                    colocada = False
                    for doc in candidatos:
                        ensayo = []
                        vetados = {a.horario.dia for a in ya}
                        for dur in sesiones:
                            nueva = hueco(m, curso, doc, dur, vetados, contexto + ensayo)
                            if nueva is None:
                                break
                            ensayo.append(nueva)
                            vetados.add(nueva.horario.dia)
                        else:
                            nuevas.extend(ensayo)
                            colocada = True
                            break
                    if not colocada:
                        fallo(f"No hay un espacio libre en el turno {turno.lower()} "
                              "(cruces de curso, docente o aula)")

            if not nuevas:
                if pendientes:
                    raise ValueError("No se pudo generar ninguna clase: " + pendientes[0]["motivo"])
                raise ValueError("Ese horario ya esta completo: no falta ninguna materia por asignar")

            # se confirma todo junto
            for a in removidas:
                self.servicio.eliminar(a.id)
            for a in nuevas:
                if a.curso not in self.cursos:
                    self.cursos.append(a.curso)
                if a.horario not in self.horarios:
                    self.horarios.append(a.horario)
                self.servicio.agregar(a)
            usados_c = {id(x.curso) for x in self.servicio.asignaciones}
            usados_h = {id(x.horario) for x in self.servicio.asignaciones}
            self.cursos[:] = [c for c in self.cursos if id(c) in usados_c]
            self.horarios[:] = [h for h in self.horarios if id(h) in usados_h]
            self.guardar()
            cursos = []
            for a in nuevas:
                c = {"semestre": a.curso.semestre, "paralelo": a.curso.paralelo}
                if c not in cursos:
                    cursos.append(c)
            return {"creadas": len(nuevas), "reemplazadas": len(removidas), "cursos": cursos,
                    "pendientes": pendientes}

    def listar_asignaciones(self, facultad="", carrera="", periodo="", semestre="", paralelo="", docente=""):
        sem = normalizar_nivel(semestre) if semestre else ""
        res = []
        for a in self.servicio.asignaciones:
            if facultad and a.curso.carrera.facultad.codigo != facultad:
                continue
            if carrera and a.curso.carrera.codigo != carrera:
                continue
            if periodo and a.curso.periodo != periodo:
                continue
            if sem and a.curso.semestre != sem:
                continue
            if paralelo and a.curso.paralelo != paralelo.upper():
                continue
            if docente and a.docente.cedula != docente:
                continue
            res.append(a)
        res.sort(key=lambda a: (a.horario.dia, a.horario.hora_inicio))
        return res

    # ------------------------------------------------------------------ datos de ejemplo (primer arranque)
    DOCENTES_EXTRA = [("1300000010", "Andrea Zambrano"), ("1300000011", "Bryan Cedeno"),
                      ("1300000012", "Carla Mendoza"), ("1300000013", "Diego Intriago"),
                      ("1300000014", "Fabiola Loor")]

    @classmethod
    def docentes_ejemplo(cls, facultad, clave="Thot2026"):
        """5 docentes mas de la facultad indicada, para probar como se reparten los horarios."""
        return [Docente(c, n, clave, facultad) for c, n in cls.DOCENTES_EXTRA]

    def agregar_docentes_ejemplo(self, codigo_facultad="FCVT", clave="Thot2026"):
        """Agrega a una base existente los docentes de ejemplo que falten. Devuelve los nuevos."""
        with self.cerrojo:
            fac = self.facultad(codigo_facultad)
            nuevos = [d for d in self.docentes_ejemplo(fac, clave)
                      if not any(u.cedula == d.cedula for u in self.usuarios)]
            self.usuarios.extend(nuevos)
            if nuevos:
                self.guardar()
            return nuevos
    def cargar_ejemplo(self, clave="Thot2026"):
        # facultades reales de la ULEAM (codigos del mapa del campus)
        fcs = Facultad("Ciencias de la Salud", "FCS")
        fiia = Facultad("Ingenieria, Industria y Arquitectura", "FIIA")
        fcvt = Facultad("Ciencias de la Vida y Tecnologia", "FCVT")
        fetah = Facultad("Educacion, Turismo, Artes y Humanidades", "FETAH")
        fcacc = Facultad("Ciencias Administrativas, Contables y Comercio", "FCACC")
        fcsdb = Facultad("Ciencias Sociales, Derecho y Bienestar", "FCSDB")
        self.facultades[:] = [fcs, fiia, fcvt, fetah, fcacc, fcsdb]
        isw = Carrera("Software", "FCVT-01", fcvt, "B16")
        iti = Carrera("Tecnologias de la Informacion", "FCVT-02", fcvt, "B16")
        civ = Carrera("Ingenieria Civil", "FIIA-01", fiia, "B08")
        self.carreras[:] = [isw, iti, civ]
        self.usuarios[:] = [
            Administrador("1300000001", "Administrador THOT", clave),
            DirectorFacultad("1300000002", "Diana Directora de Facultad", clave, fcvt),
            Coordinador("1300000003", "Carlos Coordinador", clave, fcvt, isw),
            Docente("1300000004", "Luis Docente", clave, fcvt),
            Docente("1300000006", "Marta Docente", clave, fcvt),
            Docente("1300000007", "Pedro Docente", clave, fcvt),
            Docente("1300000008", "Rosa Docente", clave, fcvt),
            Estudiante("1300000005", "Ana Estudiante", clave, fcvt, isw, "Tercero"),
        ]
        self.usuarios.extend(self.docentes_ejemplo(fcvt, clave))
        self.espacios[:] = [Aula("B16", 35, 101), Aula("B16", 40, 102), Laboratorio("B16", 40, 201, 25),
                            Aula("B08", 40, 101)]
        self.materias[:] = [
            Materia("Programacion Estructurada", "PRG-101", 4, isw, True, "Primero", 4),
            Materia("Matematicas Discretas", "MAT-101", 3, isw, False, "Primero", 3),
            Materia("Comunicacion Oral y Escrita", "COM-101", 2, isw, False, "Primero", 2),
            Materia("Base de Datos", "BDD-102", 4, isw, True, "Segundo", 5),
            Materia("Redes de Computadoras", "RED-103", 3, isw, False, "Segundo", 3),
        ]
        self.cursos[:] = []
        self.horarios[:] = []
        self.servicio.asignaciones[:] = []
        self.guardar()
