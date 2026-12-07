#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Genera la web en _site/ a partir de contenido/ y piezas/.

Cada texto se escribe una vez y sale en tres formas (ADR 1): página HTML para las
personas, el mismo texto en Markdown para la IA y el paquete .zip que descarga el
agente que monta la memoria. Necesita Python y el módulo markdown.

    python3 construir.py
"""
import html
import re
import shutil
import sys
import zipfile
from pathlib import Path

import markdown

RAIZ = Path(__file__).parent
SITIO = RAIZ / "_site"
CONTENIDO = RAIZ / "contenido"
PIEZAS = RAIZ / "piezas"
URL = "https://jjdeharo.github.io/memoria-expandida/"
REPO = "https://github.com/jjdeharo/memoria-expandida"
NOMBRE = "Memoria expandida"
LEMA = "Memoria compartida para los agentes de inteligencia artificial del ordenador"
VERSION = re.search(r'^VERSION = "(.+)"', (PIEZAS / "memoria.py").read_text(encoding="utf-8"), re.M).group(1)
FECHA_ZIP = (2026, 12, 7, 0, 0, 0)       # fija, para que el mismo contenido dé el mismo archivo

MENU = [("como-funciona", "Cómo funciona"), ("montaje", "Montaje"), ("piezas", "Piezas"), ("novedades", "Novedades")]
TEMAS = [("como-funciona", "Visión general"), ("perfil", "El perfil"), ("notas", "Las notas"),
         ("wiki", "La wiki de los proyectos"), ("conversaciones", "Las conversaciones"),
         ("repaso", "El repaso diario"), ("donde-va-cada-cosa", "El reparto de la información"),
         ("precauciones", "Límites y precauciones")]
PAGINAS = [t for t, _ in TEMAS] + ["montaje", "piezas", "novedades", "creditos", "privacidad"]

PROMPT_MONTAR = (f"Monta en este ordenador el sistema Memoria expandida y adáptalo a mí. Descarga {URL}memoria-expandida.zip, "
                 "descomprímelo en una carpeta nueva, lee entero el archivo MONTAJE.md y sigue sus pasos. Revisa el programa "
                 "antes de ejecutarlo y pregúntame solo los datos que no puedas saber.")
PROMPT_ACTUALIZAR = (f"Pon al día la memoria de los agentes de este ordenador con la última versión de Memoria expandida. Descarga "
                     f"{URL}memoria-expandida.zip, descomprímelo en una carpeta nueva, lee entero el archivo ACTUALIZAR.md y "
                     "sigue sus pasos. Conserva mi perfil, mis notas y mis tareas.")

CAPAS = [("perfil", "Perfil", "Se lee siempre"), ("notas", "Notas", "El índice se lee siempre"),
         ("wiki", "Wiki de los proyectos", "Se lee al entrar en cada proyecto"),
         ("conversaciones", "Conversaciones", "Se consultan para buscar algo concreto")]

ARCHIVOS = [
    ("El programa", [("memoria.py", "Crea la memoria, la conecta con los agentes, busca en las conversaciones, hace el repaso diario y comprueba que todo funciona.")]),
    ("Instrucciones para los agentes", [
        ("plantillas/instrucciones-generales.md", "Las leen todos los agentes al empezar: cómo se usa la memoria y dónde se apunta cada cosa."),
        ("plantillas/repaso-instrucciones.md", "Las recibe el agente que hace el repaso diario.")]),
    ("Plantillas del perfil y de las notas", [
        ("plantillas/perfil/nucleo.md", "El núcleo del perfil, con sus normas y los apartados por rellenar."),
        ("plantillas/perfil/entradas.md", "La bandeja de entrada, donde se apuntan los criterios nuevos."),
        ("plantillas/perfil/archivo.md", "El archivo de los criterios retirados."),
        ("plantillas/notas/MEMORY.md", "El índice de las notas.")]),
    ("Plantillas para los proyectos", [
        ("plantillas/proyecto/AGENTS.md", "La información necesaria para trabajar en un proyecto."),
        ("plantillas/proyecto/docs/adr/0000-plantilla.md", "El registro de una decisión.")]),
]

ICONOS = {  # Lucide, licencia ISC
    "copiar": '<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
    "hecho": '<path d="M20 6 9 17l-5-5"/>',
    "sol": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    "luna": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    "descargar": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
    "anterior": '<path d="m15 18-6-6 6-6"/>', "siguiente": '<path d="m9 18 6-6-6-6"/>',
}


def icono(nombre):
    return (f'<svg class="icono" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{ICONOS[nombre]}</svg>')


def leer(nombre):
    """(datos de la cabecera, texto) de una página de contenido/."""
    texto = (CONTENIDO / f"{nombre}.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return {}, texto
    return dict(re.findall(r"^(\w+): (.+)$", m.group(1), re.M)), texto[m.end():]


# ---------------------------------------------------------------- piezas de HTML
def a_html(texto):
    h = markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists", "toc"],
                          extension_configs={"toc": {"slugify": slug}})
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    h = h.replace("<table>", '<div class="tabla" tabindex="0" role="region" aria-label="Tabla"><table>').replace("</table>", "</table></div>")
    return re.sub(r"<pre>", '<pre tabindex="0">', h)


def slug(texto, separador="-"):
    for a, b in zip("áéíóúüñ", "aeiouun"):
        texto = texto.lower().replace(a, b)
    return re.sub(r"[^a-z0-9]+", separador, texto).strip(separador)


def caja_prompt(prompt, ident, rotulo):
    return (f'<div class="prompt"><div class="prompt-cab"><h2 id="r-{ident}">{rotulo}</h2>'
            f'<button type="button" class="copiar solo-js" data-copiar="{ident}">{icono("copiar")}{icono("hecho")}<span>Copiar</span></button></div>'
            f'<p id="{ident}">{html.escape(prompt)}</p></div>')


def dibujo_capas():
    capas = "".join(f'<li><a class="capa capa-{n}" href="{p}.html"><strong>{t}</strong><span>{d}</span></a></li>'
                    for n, (p, t, d) in enumerate(CAPAS, 1))
    return (f'<div class="capas"><ol aria-label="Capas de la memoria, de la que más se lee a la que menos">{capas}</ol>'
            '<a class="repasa" href="repaso.html"><svg viewBox="0 0 40 200" preserveAspectRatio="none" aria-hidden="true">'
            '<path d="M4,186 C44,150 44,50 10,18" vector-effect="non-scaling-stroke"/></svg>'
            '<span class="punta" aria-hidden="true"></span>'
            '<span class="repasa-texto"><strong>Repaso diario</strong><span>Corrige las demás capas</span></span></a></div>')


def portatil(color, cara):
    """Un portátil dormido, de la portada del artículo del blog."""
    return ('<svg class="portatil" viewBox="-285 -312 570 330" aria-hidden="true"><rect x="-210" y="-306" width="420" height="270" rx="16" fill="#5b6273" stroke="#aeb6c8" stroke-width="3"/>'
            f'<rect x="-194" y="-290" width="388" height="242" rx="6" fill="{color}"/><path d="{cara}" stroke="#fff" stroke-linecap="round" fill="none" stroke-width="11"/>'
            '<path d="M-250,-36L250,-36L280,-8Q282,0 272,0L-272,0Q-282,0 -280,-8Z" fill="#d3d8e2"/><rect x="-40" y="-34" width="80" height="8" rx="4" fill="#7d8494"/></svg>')


DURMIENTES = "".join(f'<span><i></i><i></i><i></i>{portatil(c, "M-75,-181q22,18 44,0M31,-181q22,18 44,0" + boca)}</span>' for c, boca in (
    ("#4f4ab8", "M-15,-118a15,19 0 1,0 30,0a15,19 0 1,0 -30,0"), ("#3d52ad", "M-18,-124q18,8 36,0"), ("#31699f", "M-30,-136q30,30 60,0")))
LUNA = '<svg class="marca" viewBox="0 0 32 32" aria-hidden="true"><path d="M20 4a12.5 12.5 0 1 0 8.5 17.5A10.5 10.5 0 0 1 20 4Z" fill="#ffe7a3"/></svg>'


def plantilla(nombre, titulo, resumen, cuerpo, clase=""):
    archivo = "" if nombre == "index" else f"{nombre}.html"
    grupo = "como-funciona" if nombre in dict(TEMAS) else nombre
    enlaces = "".join(f'<li><a href="{p}.html"{" aria-current=" + chr(34) + ("page" if p == nombre else "true") + chr(34) if p == grupo else ""}>{t}</a></li>'
                      for p, t in MENU)
    pestana = f"{NOMBRE}. {LEMA}" if nombre == "index" else f"{titulo} | {NOMBRE}"
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pestana}</title>
<meta name="description" content="{html.escape(resumen)}">
<link rel="canonical" href="{URL}{archivo}">
<link rel="alternate" type="text/markdown" href="{nombre}.md" title="Esta página en Markdown">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NOMBRE}">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(resumen)}">
<meta property="og:url" content="{URL}{archivo}">
<meta property="og:image" content="{URL}recursos/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Tres portátiles dormidos que comparten un sueño: las cuatro capas de la memoria">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="recursos/favicon.svg" type="image/svg+xml">
<link rel="preload" href="recursos/fuentes/nunito-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="recursos/estilos.css">
<script>(function(d){{d.classList.add("js");var t=null;try{{t=localStorage.getItem("memoria-expandida:tema")}}catch(e){{}}d.dataset.theme=t||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")}})(document.documentElement)</script>
<script src="recursos/web.js" defer></script>
</head>
<body class="{clase}">
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="cabecera"><div class="ancho">
<a class="sitio" href="./">{LUNA}<span>{NOMBRE}</span></a>
<nav aria-label="Secciones"><ul>{enlaces}</ul></nav>
<button type="button" class="tema solo-js" aria-label="Cambiar entre tema claro y oscuro" title="Cambiar entre tema claro y oscuro">{icono("luna")}{icono("sol")}</button>
</div></header>
<main id="contenido">
{cuerpo}
</main>
<footer><div class="ancho">
<p>© 2026 <a href="https://bilateria.org" target="_blank" rel="noopener">Juan José de Haro</a>. Programa: <a href="https://www.gnu.org/licenses/agpl-3.0.html" target="_blank" rel="noopener">AGPL v3</a>. Textos: <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" target="_blank" rel="noopener">CC BY-SA 4.0</a>. Hecho con IA, <a href="https://jjdeharo.github.io/miae/?nivel=4" target="_blank" rel="noopener">nivel 4 del MIAE</a>.</p>
<ul><li><a href="novedades.html">Versión {VERSION}</a></li><li><a href="creditos.html">Créditos</a></li><li><a href="privacidad.html">Privacidad</a></li><li><a href="{nombre}.md">Esta página en Markdown</a></li></ul>
</div></footer>
</body>
</html>
"""


def portada():
    return plantilla("index", NOMBRE, RESUMEN_PORTADA, f"""<section class="noche"><div class="ancho portada">
<div class="presenta">
<h1>{NOMBRE}</h1>
<p class="lema">{LEMA}</p>
<p>{RESUMEN_PORTADA}</p>
{caja_prompt(PROMPT_MONTAR, "montar", "Prompt para montarla")}
<p class="nota">Se copia en el agente, que descarga los archivos, crea la memoria y pregunta solo los datos que no puede saber.</p>
</div>
<div class="sueno"><div class="nube">{dibujo_capas()}</div><div class="durmientes">{DURMIENTES}</div></div>
</div></section>
<section class="ancho trio">
<div><h2>Requisitos</h2><p>Solo hace falta un <a href="montaje.html">agente instalado en el ordenador</a>, como Claude Code, Codex o Antigravity, sin ningún servidor ni más gasto que su suscripción.</p></div>
<div><h2>Memorias ya montadas</h2><p>Una memoria que ya funciona, también si se montó con el artículo del blog, se pone al día con <a href="novedades.html">otro prompt</a> y conserva su contenido.</p></div>
<div><h2>Archivos para la IA</h2><p>Todos los textos están también en Markdown, con un <a href="llms.txt">índice para la IA</a>, y reunidos con el programa en un <a href="memoria-expandida.zip">paquete para descargar</a>.</p></div>
</section>""", "inicio")


RESUMEN_PORTADA = ("Los agentes de IA empiezan cada sesión sin recordar la anterior. Con Memoria expandida, los criterios de la persona y "
                   "el estado de su trabajo quedan guardados en el ordenador, y todos los agentes los comparten.")


def lista_piezas():
    salida = [f'<p><a class="boton" href="memoria-expandida.zip" download>{icono("descargar")}Descargar todo en un paquete</a></p>']
    for grupo, archivos in ARCHIVOS:
        salida.append(f'<h2 id="{slug(grupo)}">{grupo}</h2>')
        for ruta, desc in archivos:
            nombre = ruta.replace("plantillas/", "")
            texto = (PIEZAS / ruta).read_text(encoding="utf-8")
            ident = slug(nombre)
            salida.append(f'<details class="pieza" id="{ident}"><summary><code>{nombre}</code><span>{desc}</span></summary>'
                          f'<div class="pieza-cuerpo"><p class="acciones"><button type="button" class="copiar solo-js" data-copiar="t-{ident}">{icono("copiar")}{icono("hecho")}<span>Copiar</span></button>'
                          f'<a class="boton discreto" href="piezas/{ruta}" download>{icono("descargar")}Descargar</a></p>'
                          f'<pre tabindex="0" id="t-{ident}">{html.escape(texto)}</pre></div></details>')
    return "\n".join(salida)


def montaje_plegado():
    _, texto = leer("montaje-ia")
    cuerpo = re.sub(r"<(/?)h(\d)", lambda m: f"<{m[1]}h{min(int(m[2]) + 1, 6)}", a_html(texto.split("\n", 1)[1]))
    return (f'<details class="pieza"><summary><code>MONTAJE.md</code><span>Instrucciones completas para el agente.</span></summary>'
            f'<div class="pieza-cuerpo texto-ia"><p class="acciones"><a class="boton discreto" href="montaje-ia.md" download="MONTAJE.md">{icono("descargar")}Descargar</a></p>{cuerpo}</div></details>')


def pagina(nombre):
    datos, texto = leer(nombre)
    cuerpo = a_html(texto)
    for marca, contenido in {"capas": lambda: f'<div class="nube">{dibujo_capas()}</div>',
                             "prompt-montar": lambda: caja_prompt(PROMPT_MONTAR, "montar", "Prompt"),
                             "prompt-actualizar": lambda: caja_prompt(PROMPT_ACTUALIZAR, "actualizar", "Prompt"),
                             "montaje-ia": montaje_plegado, "piezas": lista_piezas}.items():
        if f"<!-- {marca} -->" in cuerpo:
            cuerpo = cuerpo.replace(f"<!-- {marca} -->", contenido())
    titulo = datos["titulo"]
    articulo = f'<article class="texto"><h1>{titulo}</h1>\n{cuerpo}'
    if nombre in dict(TEMAS):
        claves = [t for t, _ in TEMAS]
        i = claves.index(nombre)
        lado = "".join(f'<li><a href="{p}.html"{" aria-current=" + chr(34) + "page" + chr(34) if p == nombre else ""}>{t}</a></li>' for p, t in TEMAS)
        pasos = ""
        if i:
            pasos += f'<a class="paso" rel="prev" href="{TEMAS[i-1][0]}.html">{icono("anterior")}{TEMAS[i-1][1]}</a>'
        if i + 1 < len(TEMAS):
            pasos += f'<a class="paso sig" rel="next" href="{TEMAS[i+1][0]}.html">{TEMAS[i+1][1]}{icono("siguiente")}</a>'
        cuerpo = (f'<div class="ancho con-lado"><nav class="lado" aria-label="Cómo funciona"><ul>{lado}</ul></nav>'
                  f'<details class="temas"><summary>Temas</summary><ul>{lado}</ul></details>'
                  f'{articulo}<nav class="pasos" aria-label="Tema anterior y siguiente">{pasos}</nav></article></div>')
    else:
        cuerpo = f'<div class="ancho">{articulo}</article></div>'
    return plantilla(nombre, titulo, datos["resumen"], cuerpo)


# ------------------------------------------------------------- Markdown y paquete
def en_markdown(nombre):
    """La página en Markdown, para la web: los enlaces llevan a los demás .md."""
    datos, texto = leer(nombre)
    if not datos:
        return texto
    capas = "\n".join(f"{n}. **{t}.** {d}." for n, (_, t, d) in enumerate(CAPAS, 1))
    piezas = "\n\n".join(f"## {g}\n\n" + "\n".join(f"- [{r.replace('plantillas/', '')}](piezas/{r}): {d}" for r, d in a) for g, a in ARCHIVOS)
    for marca, contenido in {
        "capas": capas + "\n\nEl **repaso diario** lee las conversaciones y corrige las otras tres capas.",
        "prompt-montar": f"```\n{PROMPT_MONTAR}\n```", "prompt-actualizar": f"```\n{PROMPT_ACTUALIZAR}\n```",
        "montaje-ia": "Están en [montaje-ia.md](montaje-ia.md), que en el paquete se llama `MONTAJE.md`.",
        "piezas": f"Todo junto: [memoria-expandida.zip](memoria-expandida.zip).\n\n{piezas}"}.items():
        texto = texto.replace(f"<!-- {marca} -->", contenido)
    texto = re.sub(r"\]\(([\w-]+)\.html\)", r"](\1.md)", texto).strip()
    return f"# {datos['titulo']}\n\n{texto}\n"


def indice_ia():
    temas = "\n".join(f"- [{leer(p)[0]['titulo']}]({URL}{p}.md): {leer(p)[0]['resumen']}" for p, _ in TEMAS)
    return f"""# {NOMBRE}

> {LEMA}. {RESUMEN_PORTADA} Versión {VERSION}, de Juan José de Haro.

Si te han pedido montar esta memoria en un ordenador o ponerla al día, descarga el paquete con curl, git o una herramienta que guarde el archivo, y lee sus archivos en el disco. Algunas herramientas de lectura web resumen las páginas, y el montaje necesita el texto completo.

## Montar o poner al día

- [Paquete completo]({URL}memoria-expandida.zip): el programa, las plantillas y toda la documentación
- [MONTAJE.md]({URL}montaje-ia.md): instrucciones para montarla, incluidas en el paquete
- [ACTUALIZAR.md]({URL}actualizar-ia.md): instrucciones para poner al día una ya montada, incluidas en el paquete
- [Novedades]({URL}novedades.md): cambios de cada versión
- [Piezas]({URL}piezas.md): cada archivo por separado
- [Repositorio]({REPO}): para clonarlo con git

## Cómo funciona

{temas}
"""


def en_paquete(nombre):
    """La misma página para el paquete, donde las carpetas son otras."""
    t = en_markdown(nombre)
    cambios = {"montaje-ia.md": "../MONTAJE.md", "montaje.md": "../MONTAJE.md", "novedades.md": "../NOVEDADES.md", "piezas.md": "../piezas"}
    return re.sub(r"\]\(([\w-]+\.md)\)", lambda m: f"]({cambios.get(m[1], m[1])})", t)


def paquete():
    archivos = {
        "LEEME.md": f"# {NOMBRE} {VERSION}\n\n{LEMA}, de Juan José de Haro.\n{URL}\n\n"
                    "- `MONTAJE.md`: instrucciones para que un agente de IA monte la memoria en un ordenador.\n"
                    "- `ACTUALIZAR.md`: instrucciones para poner al día una ya montada.\n"
                    "- `NOVEDADES.md`: cambios de cada versión.\n"
                    "- `explicacion/`: cómo funciona, por temas.\n"
                    "- `piezas/`: el programa (`memoria.py`) y las plantillas.\n\n"
                    "Programa: AGPL v3 o posterior. Textos y plantillas: CC BY-SA 4.0.\n",
        "MONTAJE.md": leer("montaje-ia")[1], "ACTUALIZAR.md": leer("actualizar-ia")[1],
        "NOVEDADES.md": re.sub(r"\]\(([\w-]+\.md)\)", r"](explicacion/\1)", en_markdown("novedades")),
        "LICENSE": (RAIZ / "LICENSE").read_text(encoding="utf-8"),
        "LICENSE-CONTENIDOS": (RAIZ / "LICENSE-CONTENIDOS").read_text(encoding="utf-8"),
    }
    for p, _ in TEMAS:
        archivos[f"explicacion/{p}.md"] = en_paquete(p)
    for r in sorted(PIEZAS.rglob("*")):
        if r.is_file() and "__pycache__" not in r.parts:
            archivos[f"piezas/{r.relative_to(PIEZAS).as_posix()}"] = r.read_text(encoding="utf-8")
    with zipfile.ZipFile(SITIO / "memoria-expandida.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, texto in archivos.items():
            info = zipfile.ZipInfo(nombre, FECHA_ZIP)
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, texto)


def enlaces_rotos():
    """Enlaces internos que no llevan a ningún archivo del sitio."""
    rotos = []
    for r in [*SITIO.glob("*.html"), *SITIO.glob("*.md")]:
        texto = r.read_text(encoding="utf-8")
        patron = r'(?:href|src)="([^"]+)"' if r.suffix == ".html" else r"\]\(([^)\s]+)\)"
        for destino in re.findall(patron, texto):
            if re.match(r"(https?:|#|mailto:)", destino):
                continue
            if not (SITIO / destino.split("#")[0]).exists():
                rotos.append(f"{r.name} → {destino}")
    return rotos


def main():
    shutil.rmtree(SITIO, ignore_errors=True)
    shutil.copytree(RAIZ / "recursos", SITIO / "recursos")
    shutil.copytree(PIEZAS, SITIO / "piezas", ignore=shutil.ignore_patterns("__pycache__"))
    (SITIO / "index.html").write_text(portada(), encoding="utf-8")
    (SITIO / "index.md").write_text(indice_ia(), encoding="utf-8")
    (SITIO / "llms.txt").write_text(indice_ia(), encoding="utf-8")
    for p in PAGINAS:
        (SITIO / f"{p}.html").write_text(pagina(p), encoding="utf-8")
        (SITIO / f"{p}.md").write_text(en_markdown(p), encoding="utf-8")
    for p in ("montaje-ia", "actualizar-ia"):
        (SITIO / f"{p}.md").write_text(leer(p)[1], encoding="utf-8")
    (SITIO / ".nojekyll").touch()
    direcciones = "".join(f"<url><loc>{URL}{'' if p == 'index' else p + '.html'}</loc></url>" for p in ["index", *PAGINAS])
    (SITIO / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{direcciones}</urlset>', encoding="utf-8")
    paquete()
    rotos = enlaces_rotos()
    if rotos:
        sys.exit("Enlaces rotos:\n" + "\n".join(rotos))
    print(f"{len(PAGINAS) + 1} páginas en {SITIO}")


if __name__ == "__main__":
    main()
