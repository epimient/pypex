"""Las pantallas: Portada, EscenaCombate, Pausa y Resultado (DISENO.md §3 y §5).

Es lo único que usa PyPex. Cada pantalla es un objeto con los métodos que el
motor llama (``enter``, ``update``, ``draw``, ``keypressed``...); no heredan de
nada porque no comparten código. Las reglas están en ``combate.py``.
"""

import math

import pypex as px

from combate import Accion, Combate, Equipo
from jugadores import ACEPTAR, ANTES, DESPUES, VOLVER, Humano, Maquina
from personajes import Arquera, Guerrera, Mago

ANCHO, ALTO = 640, 360
SUELO = 172          # el horizonte del campo
PANEL = 270          # empieza la franja del menú
# Pies de cada guardián del bando izquierdo (Guerrera delante, Mago y Arquera detrás).
SITIOS = [(206, 244), (132, 204), (66, 250)]
COLOR = {"Luz": (0.55, 0.75, 1.0), "Sombra": (1.0, 0.5, 0.55)}
ARTICULO = {"Guerrera": "La", "Mago": "El", "Arquera": "La"}
NOMBRE_TIPO = {"atacar": "Atacar", "defender": "Defender"}
QUE_HACE = {
    "Guerrera": {"atacar": "Espadazo: un 20 % más de daño.",
                 "habilidad": "Guardia: hasta tu próximo turno, el rival solo puede atacarla a ella."},
    "Mago": {"atacar": "Rayo: ignora la defensa del objetivo.",
             "habilidad": "Tormenta: daña a todos los enemigos con la mitad de su ataque."},
    "Arquera": {"atacar": "Flecha: doble daño si su ataque supera la defensa del objetivo.",
                "habilidad": "Flecha certera: ataca y baja 10 la defensa del objetivo para todo el combate."},
}
DEFENDER = "Recibe la mitad de daño hasta tu próximo turno."
PAD = {"dpup": "up", "dpdown": "down", "dpleft": "left", "dpright": "right",
       "a": "return", "b": "backspace", "start": "escape", "back": "escape"}

recursos = {}
opciones = {"temblor": True}


def cargar():
    """Imágenes, sonidos, fuentes y el fondo; se llama una vez desde main.load()."""
    r = recursos
    for nombre in ("guerrera", "mago", "arquera"):
        for bando in ("luz", "sombra"):
            r[nombre, bando] = px.graphics.new_sprite(f"assets/{nombre}_{bando}.png")
    r["quads"] = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(4)]
    r["sonidos"] = {n: px.audio.new_source(f"sounds/{n}.wav") for n in (
        "espada", "rayo", "flecha", "golpe", "derribo", "guardia", "defensa", "mover", "aceptar", "volver",
        "victoria")}
    r["titulo"] = px.graphics.new_font(size=36)
    r["grande"] = px.graphics.new_font(size=22)
    r["normal"] = px.graphics.new_font(size=14)
    r["chica"] = px.graphics.new_font(size=10)
    r["chispas"] = px.graphics.new_particle_system(
        colors=[(1, 1, 0.85), (1, 0.85, 0.4), (1, 0.55, 0.3)], speed=(60, 200), life=(0.15, 0.4), size=(2, 3),
        gravity=300, limit=300)
    r["fondo"] = pintar_fondo()


def sonar(nombre):
    recursos["sonidos"][nombre].play()


def pintar_fondo():
    """Un amanecer sobre las ruinas del reino, dibujado una vez en un canvas."""
    lienzo = px.graphics.new_canvas(ANCHO, ALTO)
    px.graphics.set_canvas(lienzo)
    for i in range(0, SUELO, 4):  # cielo en bandas, de noche arriba a amanecer abajo
        t = i / SUELO
        px.graphics.set_color(0.12 + 0.55 * t ** 2, 0.1 + 0.3 * t ** 2, 0.25 + 0.15 * t)
        px.graphics.rectangle("fill", 0, i, ANCHO, 4)
    px.graphics.set_color(1, 0.85, 0.6)
    px.graphics.circle("fill", 320, SUELO - 6, 26)  # el sol saliendo entre los dos bandos
    px.graphics.set_color(0.22, 0.17, 0.3)
    px.graphics.polygon("fill", [0, SUELO, 90, 120, 170, 150, 260, 104, 340, 140, 430, 110, 520, 146, 600, 118,
                                 ANCHO, 130, ANCHO, SUELO])
    px.graphics.set_color(0.15, 0.12, 0.2)
    for x in (24, 60, 96, 544, 580, 616):  # columnas rotas del templo
        alto = 60 + (x * 7) % 34
        px.graphics.rectangle("fill", x - 7, SUELO - alto, 14, alto)
        px.graphics.rectangle("fill", x - 10, SUELO - alto - 5, 20, 5)
    px.graphics.rectangle("fill", 14, SUELO - 100, 92, 8)
    for i in range(SUELO, ALTO, 2):  # suelo de piedra, más claro cerca
        t = min(1.0, (i - SUELO) / (PANEL - SUELO))
        px.graphics.set_color(0.28 + 0.18 * t, 0.24 + 0.14 * t, 0.26 + 0.1 * t)
        px.graphics.rectangle("fill", 0, i, ANCHO, 2)
    px.graphics.set_color(0.2, 0.17, 0.2)
    for y in range(SUELO + 12, ALTO, 22):
        px.graphics.line(0, y, ANCHO, y)
    px.graphics.set_canvas()
    return lienzo


def con_articulo(p, equipo=None, minuscula=False):
    articulo = ARTICULO.get(p.nombre, "")
    texto = f"{articulo.lower() if minuscula else articulo} {p.nombre}".strip()
    return f"{texto} de {equipo.nombre}" if equipo else texto


def a_quien(p):
    """«a la Guerrera», «al Mago»."""
    return "al " + p.nombre if ARTICULO.get(p.nombre) == "El" else "a " + con_articulo(p, minuscula=True)


def color(rgb, a=1.0):
    px.graphics.set_color(*rgb, a)


def texto(fuente, cadena, x, y, rgb=(1, 1, 1), ancho=None, alinear="left", sombra=True):
    px.graphics.set_font(recursos[fuente])
    if sombra:
        color((0.05, 0.03, 0.08))
        px.graphics.printf(cadena, x + 1, y + 1, ancho or ANCHO, alinear)
    color(rgb)
    px.graphics.printf(cadena, x, y, ancho or ANCHO, alinear)


def caja(x, y, w, h, borde=(0.55, 0.5, 0.65)):
    color((0.07, 0.05, 0.1), 0.92)
    px.graphics.rectangle("fill", x, y, w, h)
    color(borde)
    px.graphics.rectangle("line", x, y, w, h)


def lista(opciones_, indice, x, y, ancho, fuente="normal", alto=18, activa=True):
    """Opciones en columna; la elegida con franja, flecha y color (no solo color)."""
    for i, nombre in enumerate(opciones_):
        elegida = i == indice and activa
        if elegida:
            color((1, 0.85, 0.4), 0.18)
            px.graphics.rectangle("fill", x - 4, y + i * alto - 2, ancho, alto)
            texto(fuente, ">", x, y + i * alto, (1, 0.85, 0.4))
        texto(fuente, nombre, x + 14, y + i * alto, (1, 0.9, 0.55) if elegida else (0.85, 0.85, 0.9))


def navegar(tecla, indice, total):
    if tecla in ANTES:
        sonar("mover")
        return (indice - 1) % total
    if tecla in DESPUES:
        sonar("mover")
        return (indice + 1) % total
    return indice


def flecha_abajo(x, y, rgb):
    color(rgb)
    px.graphics.polygon("fill", [x - 5, y - 6, x + 5, y - 6, x, y])


def dibujar_guardian(p, bando, x, y, cuadro=0, girado=False, tinte=None):
    sprite = recursos[p.nombre.lower(), bando.lower()]
    px.graphics.draw(sprite, x, y, quad=recursos["quads"][cuadro], flip_x=girado, scale_x=2,
                     origin_x=16, origin_y=32, color=tinte)
    return sprite


# --- Portada ------------------------------------------------------------------------------


class Portada:
    OPCIONES = ["1 jugador", "2 jugadores", "Salir"]
    AYUDA = ["Tú llevas a Luz contra la máquina.",
             "Dos personas se turnan: con el teclado o con un mando cada una.",
             "Cierra el juego."]

    def enter(self):
        self.indice = 0
        self.tiempo = 0.0

    def update(self, dt):
        self.tiempo += dt

    def keypressed(self, key):
        self.indice = navegar(key, self.indice, len(self.OPCIONES))
        if key in ACEPTAR:
            sonar("aceptar")
            if self.indice == 2:
                px.quit()
            else:
                px.scene.switch(EscenaCombate(), self.indice + 1)
        elif key == "escape":
            px.quit()

    def gamepadpressed(self, gamepad, button):
        self.keypressed(PAD.get(button, ""))

    def draw(self):
        px.graphics.draw(recursos["fondo"])
        for i, clase in enumerate((Guerrera, Mago, Arquera)):
            p = clase()
            salto = abs(math.sin(self.tiempo * 2 + i)) * 3
            dibujar_guardian(p, "Luz", 70 + 50 * i, 250 - salto)
            dibujar_guardian(p, "Sombra", ANCHO - 70 - 50 * i, 250 - salto, girado=True)
        texto("titulo", "Guardianes", 0, 34, (1, 0.88, 0.5), alinear="center")
        texto("grande", "del Reino Antiguo", 0, 76, (0.95, 0.9, 1), alinear="center")
        caja(220, 150, 200, 74)
        lista(self.OPCIONES, self.indice, 240, 158, 172)
        texto("chica", self.AYUDA[self.indice], 0, 232, (0.95, 0.95, 1), alinear="center")
        caja(0, PANEL + 30, ANCHO, ALTO - PANEL - 30)
        texto("chica", "Flechas o WASD: elegir   ·   Enter o Espacio: aceptar   ·   Retroceso: volver   ·   "
                       "Esc: pausa   ·   F11: pantalla completa", 0, PANEL + 42, (0.85, 0.85, 0.95), alinear="center")
        texto("chica", "Mando: cruceta, A aceptar, B volver, Start pausa", 0, PANEL + 60, (0.7, 0.7, 0.8),
              alinear="center")


# --- Combate -------------------------------------------------------------------------------


class EscenaCombate:
    def enter(self, modo, empieza=0):
        self.modo = modo
        luz = Equipo("Luz", [Guerrera(), Mago(), Arquera()])
        sombra = Equipo("Sombra", [Guerrera(), Mago(), Arquera()])
        self.combate = Combate(luz, sombra, empieza)
        self.jugadores = [Humano(luz), Maquina(sombra) if modo == 1 else Humano(sombra)]
        todos = luz.personajes + sombra.personajes
        self.mostrada = {p: float(p.vida) for p in todos}  # la vida que se ve en la barra
        self.rastro = dict(self.mostrada)                     # el tramo rojo que se queda atrás
        self.objetivo_barra = {p: p.vida for p in todos}      # cambia en el impacto, no antes
        self.destello = {p: 0.0 for p in todos}
        self.dolor = {p: 0.0 for p in todos}
        self.daño_hecho = {p: 0 for p in todos}
        self.numeros = []
        self.anim = None
        self.registro = f"¡Que empiece el combate! Juega {self.combate.activo.nombre}."
        self.trauma = 0.0
        self.congelado = 0.0
        self.tiempo = 0.0
        self.final = None
        self.empezar_turno()

    # --- quién es quién y dónde está ---

    def jugador(self):
        return self.jugadores[self.combate.equipos.index(self.combate.activo)]

    def lado(self, p):
        return 0 if p in self.combate.equipos[0].personajes else 1

    def equipo_de(self, p):
        return self.combate.equipos[self.lado(p)]

    def sitio(self, p):
        x, y = SITIOS[self.equipo_de(p).personajes.index(p) % 3]
        return (x, y) if self.lado(p) == 0 else (ANCHO - x, y)

    def en_escena(self):
        """El bando que se ve jugando: durante la animación, el que acaba de actuar."""
        return self.equipo_de(self.anim["accion"].personaje) if self.anim else self.combate.activo

    def quien_juega(self):
        j = self.jugadores[self.combate.equipos.index(self.en_escena())]
        if isinstance(j, Maquina):
            return "máquina"
        return "Jugador 1" if self.modo == 1 else f"Jugador {self.combate.equipos.index(j.equipo) + 1}"

    # --- el turno ---

    def empezar_turno(self):
        self.jugador().empezar_turno(self.combate)

    def lanzar(self, accion):
        p, o = accion.personaje, accion.objetivo
        doble = isinstance(p, Arquera) and o is not None and p.ataque > o.defensa
        golpes = self.combate.aplicar(accion)
        for g in golpes:
            self.daño_hecho[g.atacante] += g.daño
        if accion.tipo == "defender":
            clase, impacto, fin = "defensa", 0.12, 0.6
        elif accion.tipo == "habilidad" and isinstance(p, Guerrera):
            clase, impacto, fin = "guardia", 0.15, 0.7
        elif accion.tipo == "habilidad" and isinstance(p, Mago):
            clase, impacto, fin = "tormenta", 0.5, 1.15
        elif isinstance(p, Guerrera):
            clase, impacto, fin = "espada", 0.24, 0.85
        else:
            clase, impacto, fin = "disparo", 0.45, 1.0
        self.anim = {"accion": accion, "golpes": golpes, "clase": clase, "t": 0.0, "impacto": impacto,
                     "fin": fin, "hecho": False}
        self.registro = self.contar(accion, golpes, doble)
        if clase == "disparo":
            sonar("flecha" if isinstance(p, Arquera) else "rayo")
        elif clase == "tormenta":
            sonar("rayo")

    def contar(self, accion, golpes, doble):
        p = accion.personaje
        quien = con_articulo(p, self.equipo_de(p))
        daños = ", ".join(f"−{g.daño}" for g in golpes)
        if accion.tipo == "defender":
            return f"{quien} se defiende."
        if accion.tipo == "habilidad":
            if isinstance(p, Guerrera):
                return f"{quien} usa Guardia: solo se la puede atacar a ella."
            return f"{quien} usa {p.HABILIDAD}: {daños}."
        extra = " ¡Doble daño!" if doble else ""
        return f"{quien} ataca {a_quien(accion.objetivo)}: {daños}.{extra}"

    def impactar(self):
        a = self.anim
        accion, golpes, clase = a["accion"], a["golpes"], a["clase"]
        p = accion.personaje
        if clase == "defensa":
            sonar("defensa")
            self.numero(p, "DEFENSA", (0.6, 0.85, 1))
        elif clase == "guardia":
            sonar("guardia")
            self.numero(p, "GUARDIA", (1, 0.85, 0.4))
            self.sacudir(0.2)
        else:
            sonar("espada" if clase == "espada" else "golpe")
        for g in golpes:
            o = g.objetivo
            self.objetivo_barra[o] = o.vida
            self.destello[o] = 0.12
            self.dolor[o] = 0.35
            x, y = self.sitio(o)
            recursos["chispas"].emit(10, x, y - 34)
            self.numero(o, f"−{g.daño}", (1, 0.95, 0.6))
            self.sacudir(0.55 if clase == "tormenta" else 0.35)
            self.congelado = max(self.congelado, 0.05)
            if g.derribado:
                sonar("derribo")
                recursos["chispas"].emit(28, x, y - 30)
                self.numero(o, "¡DERRIBADO!", (1, 0.5, 0.45), arriba=16)
                self.sacudir(0.5)
                self.congelado = 0.12
        if accion.tipo == "habilidad" and isinstance(p, Arquera) and golpes:
            self.numero(golpes[0].objetivo, "DEFENSA −10", (0.6, 0.85, 1), arriba=16)

    def numero(self, p, cadena, rgb, arriba=0):
        x, y = self.sitio(p)
        self.numeros.append({"x": x, "y": y - 104 - arriba, "texto": cadena, "rgb": rgb, "t": 0.0})

    def sacudir(self, cantidad):
        self.trauma = min(1.0, self.trauma + cantidad)

    # --- cada fotograma ---

    def update(self, dt):
        self.tiempo += dt
        self.trauma = max(0.0, self.trauma - 1.6 * dt)  # tiempo real: no se congela con el golpe
        for n in self.numeros:
            n["t"] += dt
        self.numeros = [n for n in self.numeros if n["t"] < 0.9]
        recursos["chispas"].update(dt)
        for p, meta in self.objetivo_barra.items():
            self.mostrada[p] = max(meta, self.mostrada[p] - 90 * dt) if self.mostrada[p] > meta else meta
            if self.destello[p] <= 0 and self.dolor[p] <= 0.15:
                self.rastro[p] = max(self.mostrada[p], self.rastro[p] - 40 * dt)
            self.destello[p] = max(0.0, self.destello[p] - dt)
            self.dolor[p] = max(0.0, self.dolor[p] - dt)
        if self.congelado > 0:
            self.congelado -= dt
            return
        if self.final is not None:
            self.final -= dt
            if self.final <= 0:
                px.scene.switch(Resultado(), self.combate, self.modo, self.daño_hecho)
            return
        if self.anim:
            a = self.anim
            a["t"] += dt
            if not a["hecho"] and a["t"] >= a["impacto"]:
                a["hecho"] = True
                self.impactar()
            if a["t"] >= a["fin"]:
                self.anim = None
                if self.combate.ganador:
                    self.registro = f"¡{self.combate.ganador.nombre} gana el combate!"
                    sonar("victoria")
                    self.final = 1.6
                else:
                    self.empezar_turno()
            return
        j = self.jugador()
        j.actualizar(dt)
        if j.accion:
            self.lanzar(j.accion)

    def keypressed(self, key):
        if self.anim or self.final is not None:
            if key == "escape":
                px.scene.push(Pausa())
            return
        j = self.jugador()
        paso = getattr(j, "paso", None)
        if j.tecla(key):
            if key in ACEPTAR:
                sonar("aceptar")
            elif key in VOLVER:
                sonar("volver")
            elif getattr(j, "paso", None) == paso:
                sonar("mover")
        elif key == "escape":
            px.scene.push(Pausa())

    def gamepadpressed(self, gamepad, button):
        tecla = PAD.get(button)
        if not tecla:
            return
        if tecla == "escape":
            px.scene.push(Pausa())
            return
        dueño = self.combate.equipos.index(self.combate.activo) + 1
        if self.modo == 2 and px.gamepad.get_count() >= 2 and gamepad != dueño:
            return  # con dos mandos, cada uno lleva su bando
        self.keypressed(tecla)

    # --- dibujo ---

    def draw(self):
        px.graphics.draw(recursos["fondo"])
        px.graphics.push()
        if opciones["temblor"] and self.trauma > 0:
            fuerza = self.trauma ** 2
            px.graphics.translate(7 * fuerza * math.sin(self.tiempo * 51), 5 * fuerza * math.sin(self.tiempo * 69))
        todos = sorted(self.mostrada, key=lambda p: self.sitio(p)[1])
        for p in todos:
            self.dibujar_personaje(p)
        self.dibujar_efectos()
        px.graphics.draw(recursos["chispas"])
        for n in self.numeros:
            t = n["t"]
            salto = 1 + 0.6 * max(0.0, 1 - t / 0.12)  # crece un instante y se asienta
            texto("grande" if salto > 1.2 else "normal", n["texto"], n["x"] - 60, n["y"] - 28 * t, n["rgb"],
                  ancho=120, alinear="center")
        px.graphics.pop()
        for p in todos:
            self.dibujar_placa(p)
        self.dibujar_cursor()
        self.dibujar_barra_superior()
        self.dibujar_panel()

    def desplazamiento(self, p):
        a = self.anim
        if not a or a["accion"].personaje is not p:
            return 0
        t, imp = a["t"], a["impacto"]
        avance = min(1.0, t / imp) if t < imp else max(0.0, 1 - (t - imp) / 0.3)
        avance = 1 - (1 - avance) ** 2  # sale rápido y frena
        if a["clase"] == "espada" and a["accion"].objetivo:
            distancia = abs(self.sitio(a["accion"].objetivo)[0] - self.sitio(p)[0]) - 56
        else:
            distancia = 10
        return avance * distancia * (1 if self.lado(p) == 0 else -1)

    def cuadro(self, p):
        if self.mostrada[p] <= 0 and self.objetivo_barra[p] <= 0:
            return 3
        if self.dolor[p] > 0:
            return 2
        a = self.anim
        if a and a["accion"].personaje is p and a["t"] < a["impacto"] + 0.2:
            return 1
        return 0

    def apagado(self, p):
        """En la elección de personaje, quien descansa este turno se ve más oscuro."""
        j = self.jugador()
        return (isinstance(j, Humano) and j.accion is None and j.paso == "personaje" and p.vivo
                and p in self.combate.activo.personajes and p not in self.combate.pueden_actuar())

    def dibujar_personaje(self, p):
        x, y = self.sitio(p)
        x += self.desplazamiento(p)
        cuadro = self.cuadro(p)
        respira = 1 if cuadro == 0 and math.sin(self.tiempo * 3 + x) > 0.6 else 0
        color((0, 0, 0), 0.3)
        px.graphics.ellipse("fill", x, y, 18, 4)
        if self.combate.equipos[self.lado(p)].guardia is p:
            pulso = 0.5 + 0.3 * math.sin(self.tiempo * 6)
            color((1, 0.85, 0.4), pulso)
            px.graphics.set_line_width(2)
            px.graphics.ellipse("line", x, y - 30, 26, 36)
            px.graphics.set_line_width(1)
        tinte = (0.5, 0.5, 0.55) if self.apagado(p) else None
        bando = self.equipo_de(p).nombre
        dibujar_guardian(p, bando, x, y + respira, cuadro, girado=self.lado(p) == 1, tinte=tinte)
        if self.destello[p] > 0:
            px.graphics.set_blend_mode("add")
            dibujar_guardian(p, bando, x, y, cuadro, girado=self.lado(p) == 1)
            px.graphics.set_blend_mode("alpha")
        if p.defendiendo and p.vivo:
            color((0.6, 0.85, 1), 0.8)
            ex = x + (20 if self.lado(p) == 0 else -20)
            px.graphics.polygon("line", [ex - 6, y - 44, ex + 6, y - 44, ex + 6, y - 34, ex, y - 28, ex - 6, y - 34])

    def dibujar_efectos(self):
        a = self.anim
        if not a:
            return
        p, t, imp = a["accion"].personaje, a["t"], a["impacto"]
        if a["clase"] == "disparo" and a["accion"].objetivo and 0.12 <= t < imp:
            (x0, y0), (x1, y1) = self.sitio(p), self.sitio(a["accion"].objetivo)
            k = (t - 0.12) / (imp - 0.12)
            x, y = x0 + (x1 - x0) * k, y0 - 38 + (y1 - y0) * k - 30 * math.sin(math.pi * k) * isinstance(p, Arquera)
            px.graphics.set_blend_mode("add")
            if isinstance(p, Arquera):
                color((1, 0.95, 0.8))
                direccion = 1 if self.lado(p) == 0 else -1
                px.graphics.set_line_width(2)
                px.graphics.line(x - 9 * direccion, y, x + 3 * direccion, y)
                px.graphics.set_line_width(1)
            else:
                color(COLOR[self.equipo_de(p).nombre])
                px.graphics.circle("fill", x, y, 6)
                color((1, 1, 1))
                px.graphics.circle("fill", x, y, 3)
            px.graphics.set_blend_mode("alpha")
        if a["clase"] == "tormenta" and 0.2 <= t < imp + 0.15:
            px.graphics.set_blend_mode("add")
            color((0.85, 0.9, 1), 0.9)
            px.graphics.set_line_width(2)
            for g in a["golpes"]:
                x, y = self.sitio(g.objetivo)
                puntos = [x, 0]
                for i in range(1, 7):
                    puntos += [x + (9 if (i + int(t * 30)) % 2 else -9), (y - 30) * i / 6]
                for i in range(0, len(puntos) - 2, 2):
                    px.graphics.line(*puntos[i:i + 4])
            px.graphics.set_line_width(1)
            px.graphics.set_blend_mode("alpha")

    def dibujar_placa(self, p):
        x, y = self.sitio(p)
        top = y - 82
        rgb = COLOR[self.equipo_de(p).nombre]
        texto("chica", p.nombre, x - 30, top - 12, rgb if p.vivo else (0.5, 0.5, 0.55), ancho=60, alinear="center")
        color((0.05, 0.03, 0.08))
        px.graphics.rectangle("fill", x - 25, top, 50, 6)
        ancho = 48
        color((0.85, 0.25, 0.25))
        px.graphics.rectangle("fill", x - 24, top + 1, ancho * self.rastro[p] / p.vida_max, 4)
        parte = self.mostrada[p] / p.vida_max
        color((0.35, 0.85, 0.4) if parte > 0.5 else (0.95, 0.8, 0.25) if parte > 0.25 else (0.95, 0.35, 0.3))
        px.graphics.rectangle("fill", x - 24, top + 1, ancho * parte, 4)
        texto("chica", str(round(self.mostrada[p])), x + 28, top - 4, (0.95, 0.95, 1))
        if p.recarga and p.vivo:  # reloj con los turnos que faltan para la habilidad
            color((0.95, 0.8, 0.3))
            px.graphics.circle("line", x - 34, top + 2, 6)
            texto("chica", str(p.recarga), x - 40, top - 4, (0.95, 0.8, 0.3), ancho=12, alinear="center",
                  sombra=False)
        if self.combate.equipos[self.lado(p)].guardia is p:
            texto("chica", "GUARDIA", x - 30, y + 4, (1, 0.85, 0.4), ancho=60, alinear="center")

    def dibujar_cursor(self):
        j = self.jugador()
        if self.anim or self.final is not None or not isinstance(j, Humano) or j.accion:
            return
        salto = 3 * abs(math.sin(self.tiempo * 5))
        opciones_ = j.opciones()
        if j.paso == "personaje":
            for i, p in enumerate(opciones_):
                x, y = self.sitio(p)
                flecha_abajo(x, y - 98 - salto * (i == j.indice), (1, 0.85, 0.4) if i == j.indice else (0.6, 0.55, 0.4))
        else:
            x, y = self.sitio(j.elegido)
            flecha_abajo(x, y - 98, (1, 0.85, 0.4))
        if j.paso == "objetivo":
            accion = self.accion_marcada(j)
            golpes = self.combate.prever(accion)
            for i, o in enumerate(opciones_):
                x, y = self.sitio(o)
                flecha_abajo(x, y - 98 - salto * (i == j.indice), (1, 0.4, 0.35) if i == j.indice else (0.6, 0.35, 0.3))
            for g in golpes:  # los golpes son de una copia: se busca el original por nombre
                # shortcut: supone nombres únicos en cada bando; con personajes repetidos, buscar por posición
                o = next(x for x in self.combate.rival.personajes if x.nombre == g.objetivo.nombre)
                x, y = self.sitio(o)
                aviso = f"−{g.daño}" + (" KO" if g.derribado else "")
                texto("normal", aviso, x - 40, y - 124, (1, 0.6, 0.5), ancho=80, alinear="center")

    def accion_marcada(self, j):
        return Accion(j.elegido, j.tipo, j.opciones()[j.indice])

    def dibujar_barra_superior(self):
        color((0.05, 0.03, 0.08), 0.85)
        px.graphics.rectangle("fill", 0, 0, ANCHO, 22)
        turno = self.combate.turno - (1 if self.anim and not self.combate.ganador else 0)
        texto("chica", f"Turno {turno}", 8, 6, (0.8, 0.8, 0.9))
        activo = self.en_escena()
        rgb = COLOR[activo.nombre]
        texto("normal", f"Juega {activo.nombre} · {self.quien_juega()}", 0, 3, rgb, alinear="center")
        izquierda = self.combate.equipos.index(activo) == 0
        color(rgb)
        x = 200 if izquierda else 440
        d = -1 if izquierda else 1
        px.graphics.polygon("fill", [x, 6, x, 16, x + 8 * d, 11])

    def dibujar_panel(self):
        activo = self.en_escena()
        caja(0, PANEL, ANCHO, ALTO - PANEL, COLOR[activo.nombre])
        j = self.jugador()
        caja(8, PANEL + 8, 290, ALTO - PANEL - 16)
        caja(306, PANEL + 8, 326, ALTO - PANEL - 16)
        texto("chica", self.registro, 316, PANEL + 14, (0.95, 0.95, 1), ancho=306)
        if self.final is not None:
            texto("grande", f"¡Gana {self.combate.ganador.nombre}!", 8, PANEL + 30, COLOR[self.combate.ganador.nombre],
                  ancho=290, alinear="center")
            return
        if self.anim:
            accion = self.anim["accion"]
            nombre = accion.personaje.HABILIDAD if accion.tipo == "habilidad" else NOMBRE_TIPO[accion.tipo]
            texto("grande", nombre, 8, PANEL + 30, COLOR[activo.nombre], ancho=290, alinear="center")
            return
        if j.accion:
            return
        if isinstance(j, Maquina):
            puntos = "." * (1 + int(self.tiempo * 3) % 3)
            texto("normal", f"{activo.nombre} (máquina) piensa{puntos}", 20, PANEL + 34, COLOR[activo.nombre])
            return
        opciones_ = j.opciones()
        if j.paso == "personaje":
            titulo = "Elige quién actúa"
            nombres = [f"{p.nombre}   {p.vida}/{p.vida_max}" for p in opciones_]
            p = opciones_[j.indice]
            descanso = [x.nombre for x in activo.vivos() if x not in opciones_]
            info = f"Ataque {p.ataque} · Defensa {p.defensa}. {p.HABILIDAD}: " + (
                "lista." if p.recarga == 0 else f"faltan {p.recarga} turnos.")
            if descanso:
                info += f" {descanso[0]} descansa: actuó el turno anterior."
        elif j.paso == "accion":
            p = j.elegido
            titulo = f"¿Qué hace {con_articulo(p, minuscula=True)}?"
            nombres = [p.HABILIDAD if t == "habilidad" else NOMBRE_TIPO[t] for t in opciones_]
            tipo = opciones_[j.indice]
            info = DEFENDER if tipo == "defender" else QUE_HACE.get(p.nombre, {}).get(tipo, "")
            if p.recarga:
                info += f" ({p.HABILIDAD}: faltan {p.recarga} turnos.)"
        else:
            titulo = "¿A quién?"
            nombres = [f"{o.nombre}   {o.vida}/{o.vida_max}" for o in opciones_]
            o = opciones_[j.indice]
            info = f"Defensa {o.defensa}."
            if self.combate.rival.guardia and self.combate.rival.guardia.vivo:
                info += " La Guardia obliga a atacar a la Guerrera."
        texto("normal", titulo, 18, PANEL + 13, COLOR[activo.nombre])
        lista(nombres, j.indice, 18, PANEL + 32, 272, fuente="normal", alto=17)
        texto("chica", info, 316, PANEL + 40, (0.8, 0.85, 0.95), ancho=306)
        volver = "Esc: pausa" if j.paso == "personaje" else "Retroceso: volver"
        texto("chica", f"Flechas: elegir · Enter: aceptar · {volver}", 316, ALTO - 22, (0.6, 0.6, 0.7), ancho=306)


# --- Pausa ---------------------------------------------------------------------------------


class Pausa:
    def enter(self):
        self.indice = 0

    def nombres(self):
        return ["Seguir", f"Temblor: {'sí' if opciones['temblor'] else 'no'}", "Salir a la portada"]

    def keypressed(self, key):
        self.indice = navegar(key, self.indice, 3)
        if key in VOLVER:
            sonar("volver")
            px.scene.pop()
        elif key in ACEPTAR:
            sonar("aceptar")
            if self.indice == 0:
                px.scene.pop()
            elif self.indice == 1:
                opciones["temblor"] = not opciones["temblor"]
            else:
                px.scene.switch(Portada())

    def gamepadpressed(self, gamepad, button):
        self.keypressed(PAD.get(button, ""))

    def draw(self):
        color((0, 0, 0), 0.6)
        px.graphics.rectangle("fill", 0, 0, ANCHO, ALTO)
        caja(170, 40, 300, 280)
        texto("grande", "Pausa", 170, 52, (1, 0.88, 0.5), ancho=300, alinear="center")
        lista(self.nombres(), self.indice, 200, 92, 250)
        texto("normal", "Recuerda", 190, 160, (0.9, 0.85, 1))
        y = 180
        for nombre, info in (("Guerrera", "+20 % de daño. Guardia: la atacan solo a ella."),
                             ("Mago", "Ignora la defensa. Tormenta: daña a todos."),
                             ("Arquera", "Doble si su ataque supera la defensa."),
                             ("Todos", "Defender: mitad de daño. No se repite personaje."),
                             ("", "Cada habilidad espera 2 turnos para repetirse.")):
            texto("chica", nombre, 190, y, (1, 0.85, 0.5))
            texto("chica", info, 250, y, (0.85, 0.85, 0.95), ancho=212)
            y += 24


# --- Resultado -----------------------------------------------------------------------------


class Resultado:
    OPCIONES = ["Revancha", "Volver a la portada"]

    def enter(self, combate, modo, daño_hecho):
        self.combate, self.modo, self.indice, self.tiempo = combate, modo, 0, 0.0
        mejor = max(daño_hecho, key=daño_hecho.get)
        bando = next(e for e in combate.equipos if mejor in e.personajes)
        self.mejor = f"{con_articulo(mejor, bando)}, con {daño_hecho[mejor]} de daño"

    def update(self, dt):
        self.tiempo += dt

    def keypressed(self, key):
        self.indice = navegar(key, self.indice, 2)
        if key in ACEPTAR:
            sonar("aceptar")
            if self.indice == 0:
                # Quien empieza tiene ventaja: en la revancha, empieza quien perdió.
                perdedor = next(e for e in self.combate.equipos if e is not self.combate.ganador)
                px.scene.switch(EscenaCombate(), self.modo, self.combate.equipos.index(perdedor))
            else:
                px.scene.switch(Portada())

    def gamepadpressed(self, gamepad, button):
        self.keypressed(PAD.get(button, ""))

    def draw(self):
        px.graphics.draw(recursos["fondo"])
        ganador = self.combate.ganador
        for lado, equipo in enumerate(self.combate.equipos):
            for i, p in enumerate(equipo.personajes):
                x = 60 + 70 * i if lado == 0 else ANCHO - 60 - 70 * i
                salto = abs(math.sin(self.tiempo * 5 + i)) * 8 if equipo is ganador and p.vivo else 0
                dibujar_guardian(p, equipo.nombre, x, 250 - salto, 0 if p.vivo else 3, girado=lado == 1)
        if self.modo == 1:
            titulo = "¡Victoria!" if ganador is self.combate.equipos[0] else "Derrota"
        else:
            titulo = f"¡Gana {ganador.nombre}!"
        texto("titulo", titulo, 0, 40, COLOR[ganador.nombre], alinear="center")
        texto("normal", f"{ganador.nombre} gana en {self.combate.turno} turnos.", 0, 92, alinear="center")
        texto("chica", f"Más daño: {self.mejor}.", 0, 114, (0.9, 0.9, 1), alinear="center")
        caja(220, 150, 200, 56)
        lista(self.OPCIONES, self.indice, 240, 158, 172)
