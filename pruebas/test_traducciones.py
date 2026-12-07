# SPDX-License-Identifier: AGPL-3.0-or-later
"""Comprueba que cada traducción tiene las mismas piezas que el original en castellano.

    python3 -m unittest pruebas.test_traducciones            # todos los idiomas
    IDIOMA=ca python3 -m unittest pruebas.test_traducciones  # uno
"""
import json
import os
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).parent.parent
IDIOMAS = [os.environ["IDIOMA"]] if os.environ.get("IDIOMA") else ["ca", "gl", "eu", "en"]
# Órdenes, rutas, claves y marcas que entiende el programa: no se traducen.
LITERALES = ["{MEMORIA}", "{PYTHON}", "{CONVERSACIONES}", "{DESDE}", "{CARPETA}", "{NOTAS}", "{PROYECTOS}", "{TAMANOS}", "{PASADA}",
             "{HOY}", "{ZIP}", "{VERSION}", "{FECHA}", "<!-- version -->", "`avisar_de_versiones`", "<!-- rellenar -->", "[memoria-expandida: repaso diario]", "<!-- capas -->", "<!-- prompt-montar -->",
             "<!-- prompt-actualizar -->", "<!-- montaje-ia -->", "<!-- piezas -->", "{#ya-existe}", "memoria.py crear", "memoria.py conectar",
             "memoria.py desconectar", "memoria.py buscar", "memoria.py comprobar", "memoria.py\" version", "--no-avisar", "repaso --ya", "repaso --preparar", "--version",
             "    tarea: ", "    para: persona", "    desde: 2027", "`tarea`", "`desde`", "`persona`", "`agente`", "`agente_del_repaso`",
             "`programa_del_agente`", "`proyectos`", "`modelo`", "`autoMemoryDirectory`", "`cleanupPeriodDays`", "configuracion.json",
             "instrucciones-generales.md", "repaso-instrucciones.md", "nucleo.md", "entradas.md", "archivo.md", "MEMORY.md", "AGENTS.md",
             "MONTAJE.md", "ACTUALIZAR.md", "NOVEDADES.md", "conversaciones.txt", "repaso.log", "`pendientes/`", "pythonw.exe", "ScheduledTask",
             "launchctl", "*/10 * * * *", "StartInterval", "`claude`", "`codex`", "`antigravity`"]


def pares(idioma):
    """(nombre, original, traducción) de cada archivo de texto."""
    base = RAIZ / "idiomas" / idioma
    for origen, destino in ((RAIZ / "contenido", base / "contenido"), (RAIZ / "piezas/plantillas", base / "plantillas")):
        for r in sorted(origen.rglob("*")):
            if r.is_file():
                yield r.relative_to(RAIZ).as_posix(), r, destino / r.relative_to(origen)


def forma(texto):
    """La estructura del texto, que tiene que ser la misma en todos los idiomas."""
    prosa = re.sub(r"^```.*?^```", "", texto, flags=re.M | re.S)
    return {"títulos": re.findall(r"^#+", prosa, re.M), "puntos de lista": len(re.findall(r"^ *(?:-|\d+\.) ", prosa, re.M)),
            "filas de tabla": len(re.findall(r"^\|", prosa, re.M)), "enlaces": len(re.findall(r"\]\(", prosa)),
            "enlaces internos": sorted(re.findall(r"\]\(([\w-]+\.html[^)]*)\)", prosa)),
            "páginas del sitio en direcciones": len(re.findall(r"jjdeharo\.github\.io/memoria-expandida/", texto)),
            "literales": {x: texto.count(x) for x in LITERALES if x in texto}}


def esqueleto(dato):
    if isinstance(dato, dict):
        return {k: esqueleto(v) for k, v in dato.items()}
    if isinstance(dato, list):
        return [esqueleto(v) for v in dato]
    return sorted(re.findall(r'\{[A-Z]+\}|href="[\w-]+\.\w+"|`[\w./]+`|\]\([^)]+\)', dato))


class Traducciones(unittest.TestCase):
    maxDiff = None

    def test_textos(self):
        original = json.loads((RAIZ / "textos/es.json").read_text(encoding="utf-8"))
        for idioma in IDIOMAS:
            with self.subTest(idioma):
                traducido = json.loads((RAIZ / f"textos/{idioma}.json").read_text(encoding="utf-8"))
                self.assertEqual(esqueleto(original), esqueleto(traducido))

    def test_archivos(self):
        for idioma in IDIOMAS:
            for nombre, original, traducido in pares(idioma):
                with self.subTest(f"{idioma}: {nombre}"):
                    a, b = original.read_text(encoding="utf-8"), traducido.read_text(encoding="utf-8")
                    self.assertEqual(forma(a), forma(b))
                    # Las direcciones de la web llevan al idioma que toca.
                    for resto in re.findall(r"jjdeharo\.github\.io/memoria-expandida/(\w*)", b):
                        self.assertEqual(resto, idioma)
                    # La cabecera de las páginas.
                    self.assertEqual(re.findall(r"^(titulo|resumen): \S", a, re.M), re.findall(r"^(titulo|resumen): \S", b, re.M))


if __name__ == "__main__":
    unittest.main()
