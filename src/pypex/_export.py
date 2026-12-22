# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""``pypex export`` (desde 0.6, D-054): el juego en una carpeta que se abre sin Python.

Usa PyInstaller en modo carpeta (D-046) y añade los avisos de licencia de todo
lo que lleva dentro (P10-07). Diseño en ``docs/diseno-empaquetado.md``.
"""

from __future__ import annotations

import ast
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from importlib import resources
from pathlib import Path

__all__ = ["export"]

# Componente → (nombre, licencia, textos en pypex/_licencias, dónde está su código).
# El código solo se indica cuando la licencia lo pide (MPL y LGPL).
COMPONENTS = {
    "pypex": ("PyPex {version}", "MPL-2.0", ["LICENSE.pypex-MPL-2.0.txt"],
              "https://github.com/epimient/pypex/tree/v{version}"),
    "noto": ("Noto Sans Bold (fuente)", "OFL-1.1", ["LICENSE.noto-sans-OFL-1.1.txt"], ""),
    "python": ("Python", "PSF-2.0", ["LICENSE.python.txt"], ""),
    "pygame": ("pygame-ce", "LGPL-2.1", ["LICENSE.pygame-ce-LGPL-2.1.txt", "LICENSE.sdl_gfx.txt"],
               "https://github.com/pygame-community/pygame-ce"),
    "sdl2": ("SDL2", "Zlib", ["LICENSE.sdl2.txt"], ""),
    "sdl2_image": ("SDL2_image", "Zlib", ["LICENSE.sdl2_image.txt"], ""),
    "sdl2_mixer": ("SDL2_mixer", "Zlib", ["LICENSE.sdl2_mixer.txt"], ""),
    "sdl2_ttf": ("SDL2_ttf", "Zlib", ["LICENSE.sdl2_ttf.txt"], ""),
    "freetype": ("FreeType", "FTL", ["LICENSE.freetype.txt"], ""),
    "harfbuzz": ("HarfBuzz", "MIT", ["LICENSE.harfbuzz.txt"], ""),
    "brotli": ("Brotli", "MIT", ["LICENSE.brotli.txt"], ""),
    "png": ("libpng", "libpng", ["LICENSE.png.txt"], ""),
    "jpeg": ("libjpeg-turbo", "IJG", ["LICENSE.jpeg.txt"], ""),
    "webp": ("libwebp", "BSD-3-Clause", ["LICENSE.webp.txt"], ""),
    "tiff": ("libtiff", "libtiff", ["LICENSE.tiff.txt"], ""),
    "flac": ("FLAC", "BSD-3-Clause", ["LICENSE.FLAC.txt"], ""),
    "vorbis": ("Ogg y Vorbis", "BSD-3-Clause", ["LICENSE.ogg-vorbis.txt"], ""),
    "opus": ("Opus", "BSD-3-Clause", ["LICENSE.opus.txt"], ""),
    "opusfile": ("opusfile", "BSD-3-Clause", ["LICENSE.opusfile.txt"], ""),
    "sndfile": ("libsndfile", "LGPL-2.1", ["LICENSE.sndfile.txt"],
                "https://github.com/libsndfile/libsndfile"),
    "mpg123": ("mpg123", "LGPL-2.1", ["LICENSE.mpg123.txt"], "https://www.mpg123.de/download.shtml"),
    "fluidsynth": ("FluidSynth", "LGPL-2.1", ["LICENSE.fluidsynth.txt"],
                   "https://github.com/FluidSynth/fluidsynth"),
    "xmp": ("libxmp", "MIT", ["LICENSE.xmp.txt"], ""),
    "wavpack": ("WavPack", "BSD-3-Clause", ["LICENSE.wavpack.txt"], ""),
    "portmidi": ("PortMidi", "ver el texto", ["LICENSE.portmidi.txt"], ""),
    "alsa": ("alsa-lib", "LGPL-2.1", ["LICENSE.alsa.txt"], "https://github.com/alsa-project/alsa-lib"),
    "zlib": ("zlib", "Zlib", ["LICENSE.zlib.txt"], ""),
    "openssl": ("OpenSSL", "Apache-2.0", ["LICENSE.openssl.txt"], ""),
    "expat": ("Expat", "MIT", ["LICENSE.expat.txt"], ""),
    "xz": ("liblzma (XZ Utils)", "dominio público", ["LICENSE.xz.txt"], ""),
    "bzip2": ("bzip2", "bzip2-1.0.6", ["LICENSE.bzip2.txt"], ""),
    "zstd": ("Zstandard", "BSD-3-Clause", ["LICENSE.zstd.txt"], ""),
    "libffi": ("libffi (la usa ctypes)", "MIT", ["LICENSE.libffi.txt"], ""),
    "libuuid": ("libuuid (util-linux)", "BSD-3-Clause", ["LICENSE.libuuid.txt"], ""),
    "mpdecimal": ("libmpdec (la usa decimal)", "BSD-2-Clause", ["LICENSE.mpdecimal.txt"], ""),
    "sqlite": ("SQLite", "dominio público", ["LICENSE.sqlite.txt"], ""),
    "pymunk": ("pymunk y Chipmunk2D (física)", "MIT", ["LICENSE.pymunk.txt", "LICENSE.chipmunk2d.txt"], ""),
    "cffi": ("cffi y libffi (los usa pymunk)", "MIT-0 y MIT", ["LICENSE.cffi.txt", "LICENSE.libffi.txt"], ""),
    "msvc": ("Bibliotecas de ejecución de Microsoft Visual C++ (Windows)",
             "código distribuible de Microsoft", ["LICENSE.msvc-runtime.txt"], ""),
    "gcc": ("Bibliotecas de ejecución de GCC", "GPL-3.0 con excepción de ejecución",
            ["LICENSE.gcc-GPL-3.0.txt", "LICENSE.gcc-runtime-exception.txt"], ""),
}

# Comienzo del nombre de cada biblioteca (en minúsculas y sin «lib») → componente.
# Se busca el más largo que encaje: «sdl2_image» antes que «sdl2».
LIBRARIES = {
    "sdl2_image": "sdl2_image", "sdl2_mixer": "sdl2_mixer", "sdl2_ttf": "sdl2_ttf", "sdl2": "sdl2",
    "freetype": "freetype", "harfbuzz": "harfbuzz", "brotli": "brotli", "png": "png",
    "jpeg": "jpeg", "webp": "webp", "sharpyuv": "webp", "tiff": "tiff", "flac": "flac",
    "ogg": "vorbis", "vorbis": "vorbis", "opusfile": "opusfile", "opus": "opus",
    "sndfile": "sndfile", "mpg123": "mpg123", "fluidsynth": "fluidsynth", "xmp": "xmp",
    "wavpack": "wavpack", "portmidi": "portmidi", "asound": "alsa", "z.": "zlib", "zlib": "zlib",
    "python": "python", "crypto": "openssl", "ssl": "openssl", "expat": "expat", "lzma": "xz",
    "bz2": "bzip2", "gcc_s": "gcc", "stdc++": "gcc", "zstd": "zstd",
    "ffi": "libffi", "uuid": "libuuid", "mpdec": "mpdecimal", "sqlite3": "sqlite",
    "vcruntime": "msvc", "msvcp": "msvc", "ucrtbase": "msvc", "api-ms-win-": "msvc",
}
BINARY = re.compile(r"\.(so(\.[\d.]+)?|dll|pyd)$", re.IGNORECASE)
SKIPPED = {"__pycache__", "exportado"}


class ExportError(Exception):
    """Algo impide exportar; el mensaje, en español, dice qué hacer."""


def game_name(main: Path) -> str | None:
    """El título fijo de ``px.run("…")`` en ``main.py``, si lo hay."""
    tree = ast.parse(main.read_text(encoding="utf-8"))
    modules = {"pypex"} | {
        alias.asname or alias.name for node in ast.walk(tree) if isinstance(node, ast.Import)
        for alias in node.names if alias.name == "pypex"
    }
    for node in ast.walk(tree):
        call = node.func if isinstance(node, ast.Call) else None
        if (isinstance(call, ast.Attribute) and call.attr == "run"
                and isinstance(call.value, ast.Name) and call.value.id in modules):
            title = node.args[0] if node.args else next(
                (k.value for k in node.keywords if k.arg == "title"), None)
            if isinstance(title, ast.Constant) and isinstance(title.value, str) and title.value.strip():
                return title.value
    return None


# Windows no admite estos nombres, con o sin extensión: «aux.json» tampoco.
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(\.|$)", re.IGNORECASE)


def safe_name(name: str) -> str:
    """Nombre válido para un archivo en Linux y en Windows."""
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "", name).strip(" .") or "juego"
    return f"_{name}" if RESERVED.match(name) else name


def component_of(path: Path) -> str | None:
    """Componente al que pertenece una biblioteca de ``_internal``; ``None`` si no se conoce."""
    parts = [part.lower() for part in path.parts]
    if parts[0] in ("pygame", "pymunk"):
        return parts[0]
    if parts[-1].startswith("_cffi_backend"):
        return "cffi"  # va suelto en _internal, como los módulos de Python
    loose = len(parts) == 1 and (parts[0].startswith("_") or parts[0].endswith(".pyd"))
    if "lib-dynload" in parts or loose:
        return "python"  # módulos de la biblioteca estándar (en Windows, .pyd sueltos en _internal)
    name = path.name.lower().removeprefix("lib")
    matches = [key for key in LIBRARIES if name.startswith(key)]
    return LIBRARIES[max(matches, key=len)] if matches else None


def game_files(folder: Path, output: Path) -> list[Path]:
    """Archivos del juego que se copian tal cual: todo salvo el código y lo generado."""
    found = []
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if any(part.startswith(".") or part in SKIPPED for part in relative.parts):
            continue
        if path.is_dir() or path.suffix in (".py", ".pyc") or path.resolve().is_relative_to(output):
            continue
        if any((folder / parent / "pyvenv.cfg").exists() for parent in relative.parents):
            continue  # un entorno virtual dentro de la carpeta del juego
        found.append(relative)
    return found


def _uses_physics(folder: Path) -> bool:
    """Si el juego parece usar ``px.physics``; de más solo cuesta 3,5 MB."""
    return any(b"physics" in path.read_bytes() for path in folder.rglob("*.py"))


def platform_name() -> str:
    return "windows" if sys.platform == "win32" else "linux"


def export(folder: Path, name: str | None = None, output: Path | None = None,
           console: bool = False) -> Path:
    """Exporta el juego de ``folder`` y devuelve la carpeta creada."""
    import pypex

    if sys.platform not in ("win32", "linux"):
        raise ExportError("pypex export funciona en Linux y en Windows (D-047).")
    if importlib.util.find_spec("PyInstaller") is None:
        raise ExportError(
            "Para exportar hace falta PyInstaller, que no viene con PyPex. Instálalo con:\n"
            '    pip install "pypex-engine[export]"'
        )
    folder = folder.resolve()
    main = folder / "main.py"
    if not main.is_file():
        raise ExportError(f"No existe {main}: pypex export necesita la carpeta del juego con su main.py.")
    name = safe_name(name or game_name(main) or folder.name)
    output = (output or folder / "exportado").resolve()
    target = output / f"{name}-{platform_name()}"
    _check_replaceable(target)
    version = pypex.__version__

    with tempfile.TemporaryDirectory(prefix="pypex-export-") as temporary:
        work = Path(temporary)
        fonts = resources.files("pypex") / "fonts"
        command = [
            sys.executable, "-m", "PyInstaller", str(main), "--onedir", "--noconfirm",
            "--name", name, "--distpath", str(work / "dist"), "--workpath", str(work / "build"),
            "--specpath", str(work), "--log-level", "WARN",
            "--add-data", f"{fonts}{os.pathsep}pypex/fonts",
            # GPL y solo para la terminal; pdb, cmd y asyncio la buscan, pero funcionan sin ella.
            "--exclude-module", "readline",
            "--console" if console else "--windowed",
        ]
        if _uses_physics(folder):
            command += ["--hidden-import", "pymunk"]  # px.physics lo carga sin que PyInstaller lo vea
        result = subprocess.run(command, capture_output=True, text=True, cwd=folder)
        if result.returncode != 0:
            tail = "\n".join(result.stderr.strip().splitlines()[-15:])
            raise ExportError(f"PyInstaller no pudo crear el ejecutable. Lo último que dijo:\n{tail}")
        built = work / "dist" / name
        internal = built / "_internal"
        for relative in game_files(folder, output):
            (internal / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(folder / relative, internal / relative)
        used = _check_libraries(internal)
        _write_notices(built, used | {"pypex", "noto", "python", "pygame"}, version)
        for license_file in folder.glob("LICENSE*"):
            shutil.copy2(license_file, built / license_file.name)
        if target.exists():
            shutil.rmtree(target)  # solo la exportación anterior de este juego y sistema
        output.mkdir(parents=True, exist_ok=True)
        shutil.move(str(built), str(target))
    shutil.make_archive(str(target), "zip", output, target.name)
    return target


def _check_replaceable(target: Path) -> None:
    """Solo se sustituye una exportación anterior: nunca una carpeta o un .zip del usuario."""
    archive = target.with_name(target.name + ".zip")
    folder_ok = not target.exists() or ((target / "AVISOS.txt").is_file() and (target / "_internal").is_dir())
    try:
        archive_ok = not archive.exists()
        if not archive_ok:
            with zipfile.ZipFile(archive) as z:
                archive_ok = f"{target.name}/AVISOS.txt" in z.namelist()
    except (zipfile.BadZipFile, OSError):
        archive_ok = False
    for path, ok in ((target, folder_ok), (archive, archive_ok)):
        if not ok:
            raise ExportError(
                f"Ya existe {path} y no es una exportación de PyPex: no se toca. "
                "Bórralo tú, o elige otro nombre (--name) u otra carpeta (--output)."
            )


def _check_libraries(internal: Path) -> set[str]:
    """Componentes de las bibliotecas copiadas; error si alguna no tiene aviso de licencia."""
    used, unknown = set(), []
    for path in internal.rglob("*"):
        if path.is_file() and not path.is_symlink() and BINARY.search(path.name):
            component = component_of(path.relative_to(internal))
            if component is None:
                unknown.append(path.name)
            else:
                used.add(component)
    if unknown:
        raise ExportError(
            "El juego exportado llevaría bibliotecas sin su aviso de licencia, así que no se "
            "termina la exportación:\n    " + "\n    ".join(sorted(unknown)) + "\n"
            "Suele pasar al importar un paquete que PyPex no conoce o con otro Python. "
            "Avisa en https://github.com/epimient/pypex/issues con esta lista."
        )
    return used


def _write_notices(built: Path, used: set[str], version: str) -> None:
    licenses = built / "LICENCIAS"
    licenses.mkdir()
    texts = resources.files("pypex") / "_licencias"
    rows = []
    for key in sorted(used, key=lambda key: COMPONENTS[key][0].lower()):
        title, spdx, files, source = COMPONENTS[key]
        title, source = title.format(version=version), source.format(version=version)
        for file in files:
            (licenses / file.removeprefix("LICENSE.")).write_text(
                (texts / file).read_text(encoding="utf-8"), encoding="utf-8")
        line = f"- {title}: {spdx}. LICENCIAS/{', LICENCIAS/'.join(f.removeprefix('LICENSE.') for f in files)}"
        rows.append(line + (f"\n  Código / source: {source}" if source else ""))
    (built / "AVISOS.txt").write_text(NOTICE.format(version=version, rows="\n".join(rows)),
                                      encoding="utf-8")


NOTICE = """\
Este juego se hizo con PyPex {version} y lleva dentro software de otros autores.
This game was made with PyPex {version} and includes software by other authors.

Cada componente conserva su licencia; los textos completos están en LICENCIAS/.
Each component keeps its own license; full texts are in LICENCIAS/.

{rows}

PyPex (MPL-2.0): el código de esta versión está en
https://github.com/epimient/pypex/tree/v{version} y en https://pypi.org/project/pypex-engine/.
The source code of this version is available at the addresses above.

pygame-ce y las bibliotecas LGPL están en _internal/ como archivos separados:
puedes sustituirlos por otra versión compatible y el juego las usará.
pygame-ce and the LGPL libraries are separate files in _internal/: you may
replace them with a compatible version and the game will use it.
"""
