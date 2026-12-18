# Tutorial: The Blood Hunt, supervivencia contra la horda

En este tutorial construirás **The Blood Hunt**: un cazador solo en una plaza
de noche, y aldeanos convertidos que llegan sin parar, cada minuto más. No se
gana; se aguanta. Con la espada y la ballesta encadenas **rachas** que
multiplican los puntos, las gemas que sueltan las criaturas te suben de nivel
y cada nivel te deja elegir una mejora. Al final cae la oscuridad y, de vez
en cuando, la **Luna de Sangre**.

Cada paso es un programa completo que puedes ejecutar y añade **una idea
nueva**. Al terminar el paso 6 tendrás el corazón del juego de
[`games/blood/`](../../games/blood/README.md) en un solo archivo; el paso 7
cuenta qué más tiene el juego de verdad y dónde está.

Conviene haber hecho antes el [tutorial de Invasores](README.md): aquí se
dan por sabidos `load`, `update(dt)`, `draw`, las imágenes y `keypressed`.
Lo nuevo es:

| Paso | Idea nueva | De PyPex o de Python |
| --- | --- | --- |
| 1 | Un mundo mayor que la pantalla, cámara y apuntar con el ratón | `push`, `translate`, `px.mouse.get_position`, `math.atan2` |
| 2 | Una horda que nunca se acaba | `random`, una «deuda» de criaturas por segundo |
| 3 | Espada en arco y ballesta | ángulos, `px.mouse.is_down`, `draw(..., angle=)`, modo `"add"` |
| 4 | Rachas que multiplican los puntos | un temporizador que se rompe |
| 5 | Experiencia, niveles y mejoras a elegir | `random.sample`, pausar el mundo |
| 6 | La noche: oscuridad, luces y Luna de Sangre | `new_canvas`, `set_canvas`, modos `"add"` y `"multiply"` (0.10) |
| 7 | Del tutorial al juego | escenas, `px.save`, tiras de animación, mando, `F11` |
| 8 | Repartir el juego | `pypex export` |

Los programas de los pasos 1 a 6 están en
[`examples/tutorial_blood/`](../../examples/tutorial_blood/README.md).

## Antes de empezar

Necesitas PyPex 0.10 o posterior: el paso 6 usa el canvas. Con el entorno
activado (`source .venv/bin/activate`, como en el primer tutorial), crea una
carpeta para tu juego y copia dentro la carpeta `assets/` de
`examples/tutorial_blood/`: el cazador, el aldeano (y su versión en blanco
para el destello), el tajo, el virote y una mancha de luz. Los pasos del
repositorio también se pueden ejecutar directamente:

```bash
python examples/tutorial_blood/paso1_cazador.py
```

## Paso 1 · El cazador, la plaza y la cámara

La plaza mide 1280×720, el doble que la pantalla de 640×360. El cazador
empieza en el centro y la **cámara** lo sigue:

```python
WIDTH, HEIGHT = 640, 360
MAP_W, MAP_H = 1280, 720   # la plaza es mayor que la pantalla: la cámara sigue al cazador
TILE = 32
```

### Moverse sin correr más en diagonal

Cada eje vale -1, 0 o 1 (restar dos booleanos da eso). Con dos teclas a la
vez el vector mediría 1,41: se divide por su longitud para que en diagonal no
se vaya más rápido.

```python
def move_input():
    k = px.keyboard
    mx = (k.is_down("d") or k.is_down("right")) - (k.is_down("a") or k.is_down("left"))
    my = (k.is_down("s") or k.is_down("down")) - (k.is_down("w") or k.is_down("up"))
    length = math.hypot(mx, my)
    if length > 1:  # en diagonal no se va más rápido
        mx, my = mx / length, my / length
    return mx, my
```

### La cámara

La cámara es la esquina de la plaza que se ve en la pantalla. Se pone para
que el cazador quede en el centro, pero sin enseñar lo que hay fuera de la
plaza:

```python
def follow_camera():
    # la cámara centra al cazador sin salirse de la plaza
    camera[0] = min(max(hunter["x"] - WIDTH / 2, 0), MAP_W - WIDTH)
    camera[1] = min(max(hunter["y"] - HEIGHT / 2, 0), MAP_H - HEIGHT)
```

Para dibujar, todo el mundo se desplaza al revés que la cámara con
`translate`; `push` y `pop` lo deshacen después, y lo que se dibuja fuera
(el marcador) queda quieto en la pantalla:

```python
def draw():
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_floor()
    draw_figures()
    px.graphics.pop()
    draw_hud()
```

`round` evita que las imágenes tiemblen al caer entre dos píxeles. El suelo
solo dibuja las baldosas que se ven, no las 880 de la plaza:

```python
    first_col, first_row = int(camera[0]) // TILE, int(camera[1]) // TILE
```

### Apuntar con el ratón

El ratón da su posición **en la pantalla**. Para saber dónde está en la
plaza se le suma la cámara; `math.atan2` da el ángulo desde el pecho del
cazador (8 píxeles por encima de sus pies) hasta ese punto:

```python
    mouse_x, mouse_y = px.mouse.get_position()  # en la pantalla; el mundo está desplazado por la cámara
    hunter["aim"] = math.atan2(mouse_y + camera[1] - (hunter["y"] - 8), mouse_x + camera[0] - hunter["x"])
```

El ángulo dice también hacia dónde mira: si el coseno es negativo, apunta a
la izquierda y la imagen se voltea. Las figuras se dibujan desde los pies
(`origin_x`, `origin_y`), así `hunter["y"]` es el suelo que pisa:

```python
    px.graphics.draw(hunter_image, hunter["x"], hunter["y"], flip_x=math.cos(hunter["aim"]) < 0,
                     origin_x=hunter_image.width / 2, origin_y=hunter_image.height)
```

## Paso 2 · La horda

Las criaturas aparecen **fuera de la vista**, en un anillo a unos 400 px del
cazador, para que nunca salgan de la nada delante de él:

```python
def spawn_point():
    """Un punto fuera de la vista, para que nadie aparezca delante del cazador."""
    angle = random.uniform(0, math.tau)
    distance = random.uniform(380, 440)
    x = min(max(hunter["x"] + math.cos(angle) * distance, 8), MAP_W - 8)
    y = min(max(hunter["y"] + math.sin(angle) * distance, 8), MAP_H - 8)
    return x, y
```

### Una deuda de criaturas

Si llegan 2,4 aldeanos por segundo, en un fotograma de 1/60 s llegan 0,04:
no se puede crear un trozo de aldeano. La solución es una **deuda**: cada
fotograma suma lo que toca y, cada vez que pasa de 1, sale un aldeano.

```python
SPAWN = {"rate": 2.0, "rate_growth": 0.4, "alive": 45, "alive_growth": 10, "alive_max": 100}
```

```python
    minutes = run["time"] / 60
    run["debt"] += (SPAWN["rate"] + SPAWN["rate_growth"] * minutes) * dt
    alive = min(SPAWN["alive"] + SPAWN["alive_growth"] * minutes, SPAWN["alive_max"])
    while run["debt"] >= 1 and len(enemies) < alive:
        run["debt"] -= 1
```

Cada minuto llegan más (`rate_growth`) y caben más a la vez (`alive_growth`),
hasta un tope para que el juego siga siendo legible. Nunca hay una última
oleada. Con la horda llena, la deuda no crece sin fin:

```python
    run["debt"] = min(run["debt"], 8.0)  # con la horda llena no se acumula una avalancha
```

### Perseguir sin amontonarse

Cada aldeano camina hacia el cazador. Si solo hicieran eso, acabarían todos
en el mismo píxel. Por eso cada uno se aparta de los que tiene a menos de 14
px, empujando en la dirección contraria:

```python
    for other in enemies:  # se apartan unos de otros para no amontonarse en un punto
        ox, oy = enemy["x"] - other["x"], enemy["y"] - other["y"]
        if other is not enemy and ox * ox + oy * oy < 14 * 14:
            vx, vy = vx + ox * 4, vy + oy * 4
```

Comparar cada criatura con todas las demás está bien para cien. El juego
de verdad reparte las criaturas en una rejilla (`near` en
[`caceria.py`](../../games/blood/caceria.py)) y solo compara las cercanas.

### Recibir golpes

Si un aldeano toca al cazador, le quita salud. Después hay 0,7 s de
invulnerabilidad para que veinte aldeanos no lo maten en un fotograma, y el
cazador parpadea para que se note:

```python
def hurt_hunter(amount):
    if hunter["invulnerable"] > 0:
        return
    hunter["health"] -= amount
    hunter["invulnerable"] = HUNTER["invulnerable_after_hit"]
    if hunter["health"] <= 0:
        hunter["health"] = 0
        run["state"] = "over"
```

Prueba el paso: sin armas, aguantarás unos veinte segundos.

## Paso 3 · Espada y ballesta

### La espada: un arco delante

Un tajo alcanza a todas las criaturas que estén **cerca** y **delante**, en
un arco de 120° centrado en el apuntado. Para saber si está delante se resta
su ángulo del de apuntar. El truco `(… + π) % τ - π` deja esa diferencia
entre -180° y 180°, así 350° y -10° cuentan igual:

```python
    half = math.radians(SWORD["arc"]) / 2
    for enemy in enemies:
        dx, dy = enemy["x"] - x, enemy["y"] - 6 - y
        distance = math.hypot(dx, dy)
        difference = (math.atan2(dy, dx) - aim + math.pi) % math.tau - math.pi
```

Las que están pegadas al cazador (menos de 12 px) reciben el golpe aunque
estén detrás: si no, parecería que la espada falla.

### La ballesta: virotes

Cada virote recuerda su ángulo y cuánto le queda por recorrer; se mueve en
línea recta y se para en la primera criatura que toca:

```python
def update_bolts(dt):
    for shot in bolts:
        step = CROSSBOW["speed"] * dt
        shot["x"] += math.cos(shot["angle"]) * step
        shot["y"] += math.sin(shot["angle"]) * step
        shot["left"] -= step
```

Las dos armas se disparan **mientras el botón está pulsado**, cada una con
su intervalo:

```python
    if px.mouse.is_down(1) and hunter["sword_cd"] == 0:
        swing()
    if px.mouse.is_down(2) and hunter["bow_cd"] == 0:
        shoot()
```

### Que el golpe se note

Un golpe quita vida, pinta a la criatura de blanco 0,08 s (se dibuja
`villager_flash.png`, la misma figura en blanco, porque `set_color` no tiñe
las imágenes) y la empuja hacia atrás:

```python
    enemy["flash"] = 0.08
    dx, dy = enemy["x"] - hunter["x"], enemy["y"] - hunter["y"]
    distance = math.hypot(dx, dy) or 1
    enemy["kx"], enemy["ky"] = dx / distance * knockback, dy / distance * knockback
```

El empujón se apaga solo en una décima de segundo:

```python
    calm = max(0.0, 1 - 8 * dt)  # el retroceso se apaga en una décima de segundo
```

El tajo y el virote se dibujan girados (`angle=` va en radianes, como
`atan2`) y en modo `"add"`, que **suma** su color al de debajo: brillan.

```python
    px.graphics.set_blend_mode("add")
```

## Paso 4 · Rachas y puntos

Una **racha** es una cuenta de bajas seguidas: cada baja la alarga y, si
pasan 4 segundos sin ninguna, se rompe. Cuanto más larga, más multiplica los
puntos:

```python
COMBO_WINDOW = 4.0  # segundos sin eliminar antes de que se rompa
COMBO_RANKS = [  # (eliminaciones, multiplicador, anuncio)
    (0, 1.0, ""),
    (5, 1.2, "LA CACERÍA HA COMENZADO"),
    (10, 1.5, "SED DE JUSTICIA"),
```

Cada baja suma uno, reinicia el reloj y, si cruza un umbral nuevo, sube de
rango y lo anuncia una vez:

```python
    combo["count"] += 1
    combo["timer"] = COMBO_WINDOW
    for rank, (needed, _, title) in enumerate(COMBO_RANKS):
        if combo["count"] >= needed and rank > combo["rank"]:
            combo["rank"] = rank
            announce(title)
```

```python
    run["score"] += round(VILLAGER["points"] * multiplier())
```

Cuando se rompe, el multiplicador vuelve a ×1, pero los puntos ganados se
quedan:

```python
def update_combo(dt):
    if combo["count"] == 0:
        return
    combo["timer"] -= dt
    if combo["timer"] <= 0:  # se rompe: el multiplicador vuelve a ×1, los puntos se quedan
        combo["count"], combo["rank"] = 0, 0
```

El marcador enseña la racha con una barrita que se vacía: así se ve cuánto
falta para perderla.

```python
        px.graphics.rectangle("fill", WIDTH / 2 - 30, 50, 60 * combo["timer"] / COMBO_WINDOW, 2)
```

## Paso 5 · Experiencia y mejoras

Cada aldeano suelta una gema. Las que están a menos de 60 px vuelan solas
hacia el cazador (un **imán**), y al tocarlas dan experiencia:

```python
        if distance < 60:  # el imán: las gemas cercanas vuelan hacia el cazador
            gem["x"] += dx / distance * 220 * dt
            gem["y"] += dy / distance * 220 * dt
```

Cada nivel pide algo más que el anterior:

```python
def xp_for_level(level):
    """Experiencia necesaria para pasar de ``level`` al siguiente."""
    return 5 + 4 * (level - 1) + (level - 1) ** 2 // 3
```

### Elegir una de tres

Al subir de nivel se eligen tres mejoras al azar entre las que no están al
máximo, y el juego **se detiene** hasta que pulsas 1, 2 o 3:

```python
def offer_upgrades():
    options = [key for key, data in UPGRADES.items() if hunter["upgrades"].get(key, 0) < data["max"]]
    if options:  # con todo al máximo, se sigue cazando sin parar
        run["choices"] = random.sample(options, min(3, len(options)))
        run["state"] = "upgrade"
```

Detenerlo es tan sencillo como no actualizar nada mientras el estado no sea
`"hunt"`; `draw` sigue dibujando el mundo congelado debajo:

```python
    if run["state"] != "hunt":
        return  # mejora o derrota: el mundo se queda quieto
```

Una mejora solo es un contador en `hunter["upgrades"]`. Las cifras se
calculan al usarlas, con `stat`, así nunca hay que recordar qué se multiplicó
ya:

```python
def stat(name):
    """Una cifra del cazador con sus mejoras."""
    level = hunter["upgrades"]
    if name == "damage":
        return 1 + 0.2 * level.get("silver", 0)
```

«Virote doble» dispara varios virotes en abanico, separados 0,12 radianes:

```python
    count = 1 + hunter["upgrades"].get("double", 0)
    for i in range(count):  # en abanico: 0,12 rad entre virotes
        angle = hunter["aim"] + (i - (count - 1) / 2) * 0.12
```

## Paso 6 · La noche

Hasta ahora la plaza se ve entera. De noche solo se ve lo que alumbran las
antorchas y el farol del cazador. Se hace con un **canvas**, una imagen en la
que se dibuja en lugar de en la pantalla (desde PyPex 0.10):

```python
    dark = px.graphics.new_canvas(WIDTH, HEIGHT)
```

Cada fotograma:

1. Se llena el canvas de un color oscuro: la luz que hay en todas partes.
2. Se dibujan encima las manchas de luz en modo `"add"`: donde hay luz, el
   canvas se aclara.
3. Se pone el canvas sobre la escena en modo `"multiply"`: cada píxel de la
   escena se multiplica por el del canvas. Blanco (1) lo deja igual; oscuro
   (0,38) lo apaga.

```python
def draw_light():
    """Oscuridad con la luz de las antorchas y del cazador (PyPex 0.10: canvas)."""
    ambient = (0.5, 0.3, 0.33) if run["moon"] > 0 else (0.38, 0.38, 0.5)
    dark.clear(*ambient, 1)
    px.graphics.set_canvas(dark)
    px.graphics.set_blend_mode("add")
```

```python
    px.graphics.draw(light, hunter["x"] - camera[0], hunter["y"] - 10 - camera[1], scale_x=1.9, origin_x=64, origin_y=64)
    px.graphics.set_blend_mode("alpha")
    px.graphics.set_canvas()
    px.graphics.set_blend_mode("multiply")
    px.graphics.draw(dark)
    px.graphics.set_blend_mode("alpha")
```

El canvas mide lo que la pantalla, así que las luces se colocan restando la
cámara. Las antorchas tiemblan un poco con un seno. El orden de `draw` es
lo que hace que las criaturas **no se pierdan en la oscuridad**: primero el
suelo, después la luz y, encima, las figuras:

```python
    draw_light()
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_figures()  # encima de la oscuridad: las figuras se ven siempre
```

### La Luna de Sangre

Al minuto, y después cada dos, la luz se vuelve roja durante 30 segundos: los
puntos valen el doble y la horda llega un 50 % más rápido. En el juego
empieza a los 3 minutos y dura uno; aquí va antes para verla pronto.

```python
MOON = {"first": 60, "every": 90, "length": 30, "points": 2.0, "spawn": 1.5}  # segundos; antes que en el juego
```

```python
def update_moon(dt):
    if run["moon"] > 0:
        run["moon"] = max(0.0, run["moon"] - dt)
    elif run["time"] >= run["next_moon"]:
        run["moon"] = MOON["length"]
        run["next_moon"] = run["time"] + MOON["length"] + MOON["every"]
        announce("LUNA DE SANGRE")
```

Con esto tienes el bucle completo del juego en unas 450 líneas.

## Paso 7 · Del tutorial al juego

El juego de [`games/blood/`](../../games/blood/README.md) parte de lo mismo
y añade:

- **Escenas.** Cada pantalla es un archivo (`titulo.py`, `caceria.py`,
  `pausa.py`, `mejora.py`…), como en el
  [tutorial de escenas](escenas.md). La subida de nivel es una escena
  **encima** de la cacería, que se queda dibujada y quieta debajo:

  ```python
          px.scene.push(mejora)
  ```

- **El Salón.** Cada cacería terminada se guarda con `px.save`, una sola vez
  aunque se llame dos veces, y si el disco falla el juego lo dice en lugar de
  dar la marca por registrada
  ([`registro.py`](../../games/blood/registro.py)):

  ```python
      if any(saved.get("run_id") == run["run_id"] for saved in runs):
          return True
      try:
          px.save.write(FILE, runs + [run])
      except OSError:
          return False
  ```

- **Ocho criaturas.** Un diccionario por criatura en
  [`datos.py`](../../games/blood/datos.py): el acechador rodea, el
  murciélago hace zigzag, el desollado y el barón **avisan** antes de atacar
  para que dé tiempo a esquivar (espacio).

- **Animación por tiras.** Cada acción de cada figura es una imagen con los
  fotogramas en fila, en cinco direcciones; las otras tres se dibujan
  volteadas. Un recorte (`new_quad`) por fotograma
  ([`recursos.py`](../../games/blood/recursos.py)):

  ```python
          figure, action, direction, count = path.stem.rsplit("_", 3)
  ```

  ```python
              "quads": [px.graphics.new_quad(i * width, 0, width, image.height) for i in range(count)],
  ```

  La lista de las 112 tiras está en
  [`ANIMACIONES.md`](../../games/blood/assets/ANIMACIONES.md).

- **Mando y pantalla completa.** La palanca izquierda mueve, la derecha
  apunta y los gatillos atacan. `F11` pone la pantalla completa y el juego
  la recuerda ([`estado.py`](../../games/blood/estado.py)):

  ```python
  def set_fullscreen(enabled):
      """Pone o quita la pantalla completa y lo recuerda para la próxima vez."""
      settings["fullscreen"] = enabled
      px.window.set_fullscreen(enabled)
      save_settings()
  ```

- **Sonido y temblor.** Los golpes suenan del lado donde ocurren
  (`set_pan`) y la cámara tiembla con los golpes fuertes; las dos cosas se
  pueden quitar en Opciones.

## Paso 8 · Repartir el juego

```bash
pip install "pypex-engine[export]"
pypex export games/blood
```

La guía [Publica tu juego](../publica-tu-juego.md) explica cómo subirlo a
itch.io.

## ¿Y ahora qué?

- **Otra criatura.** Añade a tu paso 6 un murciélago rápido que hace zigzag:
  suma a su velocidad un poco de la perpendicular, `(-ty, tx)`, multiplicada
  por un seno.
- **Esquivar.** Con espacio, un salto corto en la dirección en que caminas,
  invulnerable mientras dura y con un coste de aguante que se recupera solo.
- **Tu mejora.** Una entrada en `UPGRADES` y unas líneas en `stat`: un tajo
  que también sale por detrás, o virotes que atraviesan.
- **Recargar.** Seis virotes por carga y un segundo de recarga con `R`; el
  marcador los enseña.
- **Un récord.** Guarda la mejor puntuación con `px.save.write` al caer y
  enséñala en la pantalla de «HAS CAÍDO».
