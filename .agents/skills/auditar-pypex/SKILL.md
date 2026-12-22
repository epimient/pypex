---
name: auditar-pypex
description: Audita el motor PyPex de este repositorio (src/pypex, pruebas, documentación, juegos y web) y deja un informe con evidencia en docs/auditorias/. Úsala cuando pidan «audita el motor», «revisa PyPex entero», «busca fallos en el motor» o /auditar-pypex. No es para revisar un juego hecho con PyPex ni un solo cambio.
---

# Auditar PyPex

Una auditoría busca fallos, no los arregla. Se reproduce cada hallazgo antes de
anotarlo y se compara con la auditoría anterior para ver qué se cerró y qué
sigue abierto. Todo se redacta en español (AGENTS.md).

## 0. Preparar

1. Lee `AGENTS.md`, `docs/decisiones/README.md` y `docs/contrato-api.md`: lo que
   contradiga una decisión aceptada es un hallazgo; lo que la decisión acepta
   como límite, no.
2. Anota el commit (`git rev-parse --short HEAD`), `git status` y la versión
   (`python -c "import pypex; print(pypex.__version__)"`).
3. Abre la auditoría más reciente de `docs/auditorias/` si existe y mira qué
   cambió desde su commit: `git log --oneline <commit>..HEAD` y
   `git diff --stat <commit>..HEAD -- src`. Revisa primero lo cambiado.

No toques `course_videogame/` ni otros archivos sin seguimiento: son del autor.

## 1. Comprobaciones automáticas

Todas a la vez, cada una en segundo plano o en otra terminal. Las pruebas,
partidas en grupos de 9 archivos:

```bash
ls tests/test_*.py | xargs -n 9 | while read f; do .venv/bin/python -m pytest -q -o addopts="" $f & done; wait
uvx -q pyflakes src tests web
uvx -q reuse lint -l | grep -v '^course_videogame'
git diff --check -- src tests docs
uv run -q --no-project --with-requirements web/requirements.txt python web/build.py /tmp/web-auditoria
```

Y los juegos, uno por uno (sale 0 y la captura no está en negro):

```bash
for g in games/*/ examples/*/; do .venv/bin/python -m pypex doctor "$g" | grep -E '^\[(error|aviso)\]' && echo "^ $g"; done
.venv/bin/python -m pypex run games/robots --headless --frames 300 --seed 1 \
  --press return@5 --press return@30 --press right@60+120 --press space@90 --screenshot /tmp/robots.png
```

Repite la segunda orden con cada juego de `games/`, con las teclas que pida su
portada (están en su `README.md`). Mira cada captura.

Si una prueba falla, repítela sola antes de anotarla: las de tiempo
(`test_audio_pitch_live.py`) a veces fallan en una máquina cargada.

## 2. Revisión a mano

Recorre `src/pypex/` módulo por módulo con esta lista. Para cada sospecha,
escribe un caso mínimo que la demuestre (un `main.py` de pocas líneas o una
llamada en `python -c`) y ejecútalo; si no se reproduce, va como «sospecha».

| Zona | Qué buscar |
| --- | --- |
| Contrato | Cada nombre de `docs/contrato-api.md` existe con esa firma, y cada nombre de `__all__` está en el contrato. Las marcas «desde 0.N» son correctas. |
| Errores | Un tipo equivocado da `TypeError` y un valor fuera de rango, `ValueError` (D-063). El mensaje está en español, dice qué se recibió y cómo arreglarlo. |
| Fronteras de confianza | `save.py`, `tilemap.py`, `_export.py`, `_mcp.py`, `cli.py`: rutas que salen de su carpeta, archivos corruptos, nombres raros, entradas enormes. |
| Estado entre partidas | Lo global (teclas, cámara, color, escenas, temporizadores, audio, física) vuelve a cero en cada `px.run()`; `--watch` y las pruebas lo necesitan. |
| Bucle y rendimiento | Superficies, fuentes o listas creadas en cada fotograma; cachés que crecen sin límite; trabajo dentro de `draw` que podría ir en `load`. Mide con `pypex run --stats` o `--profile` antes de afirmarlo. |
| Plataformas | `open()` sin `encoding="utf-8"`, rutas con `/` fijas, nombres con mayúsculas que fallan en Linux, señales o permisos solo de Linux. Windows se comprueba en la integración continua. |
| Filosofía (D-022) | Nada obliga a usar clases, escenas o registros. El juego nunca necesita tocar Pygame para lo normal. |
| Licencias (D-040) | Archivos nuevos con licencia en `REUSE.toml`, cabecera SPDX en los `.py` de `src` y `tests`, recursos con origen anotado. |
| Documentación | Ejemplos de `docs/` y de la web que ya no funcionan; enlaces rotos; `CHANGELOG.md` al día. |
| Deuda | `grep -rn "shortcut:" src` y pendientes de la última entrada de `docs/bitacora.md`: ¿alguno ya molesta? |

## 3. Clasificar

| Gravedad | Cuándo |
| --- | --- |
| Crítica | Pierde datos, ejecuta o borra fuera de su carpeta, o rompe todos los juegos. |
| Alta | Un uso normal de la API falla, se cuelga o da un resultado falso. |
| Media | Falla en un caso raro, en un solo sistema o con un mensaje que confunde. |
| Baja | Rendimiento, documentación o estilo que no cambia el resultado. |

Cada hallazgo lleva su estado: **confirmado** (se reprodujo, con la orden o el
código), **sospecha** (razonado, no reproducido) o **no probado** (falta un
sistema o un aparato, por ejemplo Windows real o un mando).

## 4. Informe

Crea `docs/auditorias/AAAA-MM-DD.md` (CC BY 4.0, como el resto de `docs/`):

```markdown
# Auditoría del motor · AAAA-MM-DD

Commit `abc1234`, PyPex 0.N.0, sistema probado: Linux … / Python 3.1x.

## Resultado de las comprobaciones
| Comprobación | Resultado |
| pytest | N pasan, N omitidas, N fallan |
| …

## Hallazgos
### A-1 · Título corto (gravedad, estado)
- **Dónde:** `src/pypex/archivo.py:123`
- **Qué pasa:** …
- **Cómo reproducirlo:** orden o código mínimo y lo que sale.
- **Propuesta:** el arreglo más pequeño; si cambia la API, necesita decisión.

## Desde la auditoría anterior
Cerrados: … · Siguen abiertos: …

## No revisado
…
```

Añade después una entrada en `docs/bitacora.md` que enlace el informe (AGENTS.md
lo exige para cerrar la tarea). No arregles nada durante la auditoría: al acabar,
presenta los hallazgos ordenados por gravedad y pregunta cuáles se corrigen. Cada
arreglo es luego una tarea propia, con su prueba.
