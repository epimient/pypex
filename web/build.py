"""Genera la web de PyPex a partir de la documentación del repositorio.

Convierte los .md públicos en páginas HTML con la plantilla de web/, añade la
portada y un índice para el menú de búsqueda, y deja todo en _site/ (o en la
carpeta que se indique). Necesita markdown-it-py, mdit-py-plugins y Pygments:

    pip install -r web/requirements.txt
    python web/build.py            # crea _site/
    python -m http.server -d _site # y se abre en http://localhost:8000
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

from markdown_it import MarkdownIt
from mdit_py_plugins.anchors import anchors_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

WEB = Path(__file__).resolve().parent
RAIZ = WEB.parent
GITHUB = "https://github.com/epimient/pypex"
SITIO = "https://epimient.github.io/pypex/"
# Lo que lleva llms-full.txt: suficiente para programar un juego sin abrir más páginas.
COMPLETO = ["docs/inicio-rapido.md", "docs/tutorial/escenas.md", "docs/fisica.md", "docs/referencia-api.md"]

# (archivo, dirección, nombre en el menú, grupo). El orden es el de la navegación.
PAGINAS = [
    ("docs/inicio-rapido.md", "inicio-rapido", "Inicio rápido", "Empieza"),
    ("docs/tutorial/README.md", "tutorial", "Tutorial: Invasores", "Aprende"),
    ("docs/tutorial/brinco.md", "tutorial-brinco", "Tutorial: Brinco", "Aprende"),
    ("docs/tutorial/fortin.md", "tutorial-fortin", "Tutorial: Fortín", "Aprende"),
    ("docs/tutorial/escenas.md", "escenas", "Escenas", "Aprende"),
    ("docs/tutorial/derribo.md", "tutorial-derribo", "Tutorial: Derribo", "Aprende"),
    ("docs/fisica.md", "fisica", "Física", "Aprende"),
    ("docs/tutorial/titanes.md", "tutorial-titanes", "Tutorial: Noche de titanes", "Aprende"),
    ("games/robots/README.md", "noche-de-titanes", "Juego: Noche de titanes", "Aprende"),
    ("docs/tutorial/blood.md", "tutorial-blood", "Tutorial: The Blood Hunt", "Aprende"),
    ("games/blood/README.md", "the-blood-hunt", "Juego: The Blood Hunt", "Aprende"),
    ("docs/tutorial/luciernaga.md", "tutorial-luciernaga", "Tutorial: Luciérnaga", "Aprende"),
    ("games/pinball/README.md", "luciernaga", "Juego: Luciérnaga", "Aprende"),
    ("docs/tutorial/polvareda.md", "tutorial-polvareda", "Tutorial: Polvareda", "Aprende"),
    ("games/motocross/README.md", "polvareda", "Juego: Polvareda", "Aprende"),
    ("docs/tutorial/guardianes.md", "tutorial-guardianes", "Tutorial: Guardianes (POO)", "Aprende"),
    ("games/guardianes/README.md", "guardianes", "Juego: Guardianes", "Aprende"),
    ("docs/referencia-api.md", "referencia", "Referencia de la API", "Referencia"),
    ("docs/contrato-api.md", "contrato", "Contrato de la API", "Referencia"),
    ("docs/cambios-1.0.md", "cambios-1-0", "Pasar de 0.5 a 1.0", "Referencia"),
    ("docs/publica-tu-juego.md", "publica-tu-juego", "Publica tu juego", "Publica"),
    ("docs/ia.md", "ia", "PyPex y la IA", "IA"),
    ("docs/licencia.md", "licencia", "Licencia", "Proyecto"),
    ("docs/licencia-preguntas.md", "licencia-preguntas", "Preguntas sobre la licencia", "Proyecto"),
    ("docs/compatibilidad.md", "compatibilidad", "Compatibilidad", "Proyecto"),
    ("docs/prueba-externa.md", "prueba-externa", "Prueba PyPex", "Proyecto"),
    ("CHANGELOG.md", "cambios", "Registro de cambios", "Proyecto"),
]
GRUPOS = ["Empieza", "Aprende", "Referencia", "Publica", "IA", "Proyecto"]
DIRECCION = {origen: f"docs/{slug}/" for origen, slug, _, _ in PAGINAS}


def version() -> str:
    texto = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
    return re.search(r'^version = "([^"]+)"', texto, re.M).group(1)


def colorear(codigo: str, lenguaje: str, _attrs: str) -> str:
    try:
        lexer = get_lexer_by_name(lenguaje) if lenguaje else TextLexer()
    except ClassNotFound:
        lexer = TextLexer()
    cuerpo = highlight(codigo, lexer, HtmlFormatter(nowrap=True))
    etiqueta = html.escape(lenguaje or "texto")
    return f'<pre class="codigo" data-lenguaje="{etiqueta}"><code>{cuerpo}</code></pre>\n'


def destino(href: str, origen: str, raiz: str) -> str:
    """Enlace de un .md: a su página si se publica; si no, a GitHub."""
    if re.match(r"^[a-z]+:|^#|^//", href):
        return href
    ruta, _, ancla = href.partition("#")
    if not ruta:
        return href
    archivo = str(PurePosixPath(*_normalizar(PurePosixPath(origen).parent / ruta)))
    ancla = f"#{ancla}" if ancla else ""
    if archivo in DIRECCION:
        return raiz + DIRECCION[archivo] + ancla
    tipo = "tree" if ruta.endswith("/") or (RAIZ / archivo).is_dir() else "blob"
    return f"{GITHUB}/{tipo}/main/{archivo}{ancla}"


def _normalizar(ruta: PurePosixPath) -> list[str]:
    partes: list[str] = []
    for parte in ruta.parts:
        if parte == "..":
            partes.pop()
        elif parte not in (".", ""):
            partes.append(parte)
    return partes


def nuevo_md(origen: str, raiz: str) -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": True, "highlight": colorear}).enable("table")
    md.enable("strikethrough")
    anchors_plugin(md, min_level=2, max_level=3, permalink=True, permalinkSymbol="#")
    md.validateLink = lambda url: True
    normal = md.renderer.rules.get("link_open")

    def link_open(renderer, tokens, idx, options, env):
        token = tokens[idx]
        token.attrSet("href", destino(token.attrGet("href") or "", origen, raiz))
        if (token.attrGet("href") or "").startswith("http"):
            token.attrSet("rel", "noopener")
        if normal:
            return normal(tokens, idx, options, env)
        return renderer.renderToken(tokens, idx, options, env)

    md.add_render_rule("link_open", link_open)
    md.add_render_rule("table_open", lambda *a: '<div class="tabla"><table>\n')
    md.add_render_rule("table_close", lambda *a: "</table></div>\n")
    return md


def secciones(tokens) -> list[tuple[int, str, str, str]]:
    """(nivel, id, texto, primer párrafo) de los títulos 2 y 3, para el índice y el menú."""
    lista = []
    for i, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag in ("h2", "h3"):
            texto = tokens[i + 1].content.replace("`", "")
            lista.append((int(token.tag[1]), token.attrGet("id") or "", texto, primer_parrafo(tokens[i + 3:], hasta_titulo=True)))
    return lista


def primer_parrafo(tokens, hasta_titulo: bool = False) -> str:
    for i, token in enumerate(tokens):
        if hasta_titulo and token.type == "heading_open":
            return ""
        if token.type == "paragraph_open":
            texto = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", tokens[i + 1].content)
            return texto.replace("`", "").replace("**", "")[:180]
    return ""


EJEMPLO = """import pypex as px

x = 300

def update(dt):
    global x
    if px.keyboard.is_down("right"):
        x += 200 * dt
    if px.keyboard.is_down("left"):
        x -= 200 * dt

def draw():
    px.graphics.set_color(1, 0.8, 0.2)
    px.graphics.rectangle("fill", x, 220, 40, 40)
    px.graphics.print("Flechas para moverte", 10, 10)

px.run("Mi juego", 640, 480)
"""


def logo_animado() -> str:
    """El SVG del logotipo, dentro de la página, preparado para dibujarse."""
    svg = (RAIZ / "assets" / "PYPEX_logo.svg").read_text(encoding="utf-8")
    svg = svg[svg.index("<svg"):]
    svg = re.sub(r'\s(width|height)="[^"]*"', "", svg, count=2)
    svg = svg.replace('role="img" aria-labelledby="title desc"', 'aria-hidden="true" focusable="false"')
    svg = re.sub(r"<title.*?</desc>", "", svg, flags=re.S)
    svg = svg.replace("<path ", '<path pathLength="1" ')
    svg = svg.replace('<g stroke="url(#pypex-gradient)"', '<g class="logo-contorno" stroke="url(#pypex-gradient)"')
    svg = svg.replace('<use xlink:href="#pypex-letterforms" fill=', '<use class="logo-relleno" xlink:href="#pypex-letterforms" fill=')
    return svg


def rellenar(plantilla: str, **campos: str) -> str:
    for nombre, valor in campos.items():
        plantilla = plantilla.replace("{{" + nombre + "}}", valor)
    return plantilla


def navegacion(actual: str, raiz: str) -> str:
    partes = []
    for grupo in GRUPOS:
        enlaces = []
        for origen, slug, nombre, g in PAGINAS:
            if g != grupo:
                continue
            marca = ' aria-current="page"' if origen == actual else ""
            enlaces.append(f'<li><a href="{raiz}docs/{slug}/"{marca}>{html.escape(nombre)}</a></li>')
        partes.append(f'<p class="nav-grupo">{grupo}</p><ul>{"".join(enlaces)}</ul>')
    return "\n".join(partes)


def construir(salida: Path) -> None:
    plantilla = (WEB / "plantilla.html").read_text(encoding="utf-8")
    ver = version()
    if salida.exists():
        shutil.rmtree(salida)
    salida.mkdir(parents=True)
    indice = []

    for n, (origen, slug, nombre, grupo) in enumerate(PAGINAS):
        raiz = "../../"
        texto = (RAIZ / origen).read_text(encoding="utf-8")
        md = nuevo_md(origen, raiz)
        tokens = md.parse(texto)
        cuerpo = md.renderer.render(tokens, md.options, {})
        titulo = next((tokens[i + 1].content for i, t in enumerate(tokens) if t.tag == "h1"), nombre)
        lista = secciones(tokens)
        toc = "".join(
            f'<li class="nivel-{nivel}"><a href="#{ident}">{html.escape(t)}</a></li>'
            for nivel, ident, t, _ in lista
        )
        anterior = PAGINAS[n - 1] if n else None
        siguiente = PAGINAS[n + 1] if n + 1 < len(PAGINAS) else None
        pie = '<nav class="paso" aria-label="Páginas vecinas">'
        if anterior:
            pie += f'<a class="anterior" href="{raiz}docs/{anterior[1]}/"><span>Anterior</span>{html.escape(anterior[2])}</a>'
        if siguiente:
            pie += f'<a class="siguiente" href="{raiz}docs/{siguiente[1]}/"><span>Siguiente</span>{html.escape(siguiente[2])}</a>'
        pie += "</nav>"
        contenido = (
            f'<div class="doc">'
            f'<aside class="lateral" aria-label="Documentación">{navegacion(origen, raiz)}</aside>'
            f'<article class="prosa" id="contenido">{cuerpo}'
            f'<p class="editar"><a href="{GITHUB}/blob/main/{origen}" rel="noopener">Ver o corregir esta página en GitHub</a></p>'
            f"{pie}</article>"
            f'<aside class="toc" aria-label="En esta página">'
            f'{"<p>En esta página</p><ul>" + toc + "</ul>" if toc else ""}</aside>'
            f"</div>"
        )
        pagina = rellenar(
            plantilla,
            titulo=html.escape(f"{titulo.replace('`', '')} · PyPex"),
            descripcion=html.escape(primer_parrafo(tokens)),
            raiz=raiz,
            clase="pagina-doc",
            grupo=grupo,
            contenido=contenido,
            version=ver,
        )
        destino_html = salida / "docs" / slug / "index.html"
        destino_html.parent.mkdir(parents=True)
        destino_html.write_text(pagina, encoding="utf-8")
        url = f"docs/{slug}/"
        indice.append({"t": nombre, "g": grupo, "u": url, "x": primer_parrafo(tokens)})
        for nivel, ident, t, resumen in lista:
            indice.append({"t": t, "g": nombre, "u": f"{url}#{ident}", "n": nivel, "x": resumen})

    inicio = rellenar(
        (WEB / "inicio.html").read_text(encoding="utf-8"),
        version=ver, raiz="", logo=logo_animado(), ejemplo=colorear(EJEMPLO, "python", ""),
    )
    (salida / "index.html").write_text(
        rellenar(
            plantilla,
            titulo="PyPex · Motor 2D en Python",
            descripcion="Motor 2D en Python, sencillo: escribes load, update y draw, y PyPex se encarga del resto.",
            raiz="",
            clase="pagina-inicio",
            grupo="Inicio",
            contenido=inicio,
            version=ver,
        ),
        encoding="utf-8",
    )
    error = rellenar((WEB / "404.html").read_text(encoding="utf-8"), raiz="/pypex/")
    (salida / "404.html").write_text(
        rellenar(plantilla, titulo="No existe · PyPex", descripcion="", raiz="/pypex/",
                 clase="pagina-error", grupo="", contenido=error, version=ver),
        encoding="utf-8",
    )

    menu = {
        "grupos": [
            {"nombre": g, "paginas": [{"t": nombre, "u": f"docs/{slug}/"} for _, slug, nombre, gg in PAGINAS if gg == g]}
            for g in GRUPOS
        ],
        "indice": indice,
    }
    (salida / "indice.json").write_text(json.dumps(menu, ensure_ascii=False), encoding="utf-8")

    for archivo in ("estilos.css", "web.js"):
        shutil.copy2(WEB / archivo, salida / archivo)
    shutil.copytree(WEB / "fuentes", salida / "fuentes")
    shutil.copytree(WEB / "img", salida / "img")
    shutil.copy2(RAIZ / "assets" / "PYPEX_logo.svg", salida / "img" / "pypex.svg")
    para_agentes(salida, indice)
    (salida / ".nojekyll").write_text("", encoding="utf-8")


def markdown_publico(origen: str) -> str:
    """El .md con sus enlaces a otros archivos del repositorio convertidos en direcciones completas."""
    def cambiar(m: re.Match[str]) -> str:
        ruta = m[1].partition("#")[0]
        existe = ruta and (RAIZ / origen).parent.joinpath(unquote(ruta)).exists()  # lista[i](x) no es un enlace
        return f"]({destino(m[1], origen, SITIO)})" if existe else m[0]

    return re.sub(r"\]\(([^)\s]+)\)", cambiar, (RAIZ / origen).read_text(encoding="utf-8"))


def para_agentes(salida: Path, indice: list[dict]) -> None:
    """llms.txt, llms-full.txt, cada página en Markdown y las skills en .zip (D-082)."""
    lineas = [
        "# PyPex", "",
        "> Motor 2D en Python, en español. Un juego es un main.py con load(), update(dt) y draw(), y px.run() al final.",
        "", f"Versión de estos documentos: {version()}. Se instala con `pip install pypex-engine` y se importa con "
        "`import pypex as px`. No es Pygame ni LÖVE: comprueba cada nombre en la referencia. "
        f"Todo lo esencial en un archivo: {SITIO}llms-full.txt",
    ]
    resumen = {entrada["u"]: entrada["x"] for entrada in indice}
    for grupo in GRUPOS:
        lineas += ["", f"## {grupo}", ""]
        for origen, slug, nombre, g in PAGINAS:
            if g == grupo:
                texto = " ".join(resumen[f"docs/{slug}/"].split())
                lineas.append(f"- [{nombre}]({SITIO}docs/{slug}/index.md): {texto}")
                (salida / "docs" / slug / "index.md").write_text(markdown_publico(origen), encoding="utf-8")
    (salida / "llms.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    (salida / "llms-full.txt").write_text(
        "\n\n---\n\n".join(markdown_publico(origen) for origen in COMPLETO), encoding="utf-8"
    )
    for skill in sorted((RAIZ / "skills").glob("*/SKILL.md")):
        carpeta = skill.parent
        with zipfile.ZipFile(_nueva(salida / "skills" / f"{carpeta.name}.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for archivo in sorted(carpeta.rglob("*")):
                if archivo.is_file() and "__pycache__" not in archivo.parts:
                    z.write(archivo, archivo.relative_to(carpeta.parent))


def _nueva(ruta: Path) -> Path:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    return ruta


def enlaces_rotos(salida: Path) -> list[str]:
    """Enlaces internos de la web que no llevan a una página o a un ancla que exista."""
    ids: dict[Path, set[str]] = {}

    def anclas(pagina: Path) -> set[str]:
        if pagina not in ids:
            ids[pagina] = set(re.findall(r'id="([^"]+)"', pagina.read_text(encoding="utf-8")))
        return ids[pagina]

    rotos = []
    for pagina in sorted(salida.rglob("*.html")):
        if pagina.name == "404.html":  # sus enlaces son absolutos (/pypex/), solo valen publicados
            continue
        for href in re.findall(r'href="([^"]+)"', pagina.read_text(encoding="utf-8")):
            href = href.removeprefix(SITIO) if href.endswith((".txt", ".zip")) else href
            if re.match(r"^[a-z]+:", href):
                continue
            ruta, _, ancla = href.partition("#")
            base = salida if ruta.endswith((".txt", ".zip")) else pagina.parent
            destino_html = (base / ruta).resolve() if ruta else pagina
            if destino_html.is_dir():
                destino_html = destino_html / "index.html"
            if not destino_html.exists():
                rotos.append(f"{pagina.relative_to(salida)}: {href}")
            elif ancla and destino_html.suffix == ".html" and unquote(ancla) not in anclas(destino_html):
                rotos.append(f"{pagina.relative_to(salida)}: {href}")
    return rotos


if __name__ == "__main__":
    carpeta = (Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "_site").resolve()
    construir(carpeta)
    rotos = enlaces_rotos(carpeta)
    if rotos:
        sys.exit("Enlaces rotos en la web:\n  " + "\n  ".join(rotos))
    print(f"Web creada en {carpeta}")
