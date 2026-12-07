#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Genera la web en _site/ a partir de contenido/ y piezas/.

Cada texto se escribe una vez y sale en tres formas (ADR 1): página HTML para las
personas, el mismo texto en Markdown para la IA y el paquete .zip que descarga el
agente que monta la memoria. Necesita Python y el módulo markdown.

    python3 construir.py
"""
import html
import json
import re
import shutil
import sys
import unicodedata
import zipfile
from pathlib import Path

import markdown

RAIZ = Path(__file__).parent
PIEZAS = RAIZ / "piezas"
RAIZ_SITIO = RAIZ / "_site"
RAIZ_URL = "https://jjdeharo.github.io/memoria-expandida/"
REPO = "https://github.com/jjdeharo/memoria-expandida"
VERSION = re.search(r'^VERSION = "(.+)"', (PIEZAS / "memoria.py").read_text(encoding="utf-8"), re.M).group(1)
FECHA_ZIP = (2026, 12, 7, 0, 0, 0)       # fija, para que el mismo contenido dé el mismo archivo

# El castellano va en la raíz del sitio, y cada uno de los demás, en su carpeta.
IDIOMAS = {"es": "es_ES", "ca": "ca_ES", "gl": "gl_ES", "eu": "eu_ES", "en": "en_GB"}
TEXTOS = {i: json.loads((RAIZ / "textos" / f"{i}.json").read_text(encoding="utf-8")) for i in IDIOMAS}
TEMAS = list(TEXTOS["es"]["temas"])
PAGINAS = [*TEMAS, "montaje", "piezas", "novedades", "creditos", "privacidad"]


def elegir_idioma(idioma):
    """Prepara todo para generar el sitio en ese idioma."""
    global IDIOMA, T, SITIO, URL, BASE, CONTENIDO, PLANTILLAS, NOMBRE
    IDIOMA, T = idioma, TEXTOS[idioma]
    propio = idioma == "es"
    SITIO = RAIZ_SITIO if propio else RAIZ_SITIO / idioma
    URL = RAIZ_URL if propio else f"{RAIZ_URL}{idioma}/"
    BASE = "" if propio else "../"        # de una página a lo común, que está en la raíz
    CONTENIDO = RAIZ / "contenido" if propio else RAIZ / "idiomas" / idioma / "contenido"
    PLANTILLAS = PIEZAS / "plantillas" if propio else RAIZ / "idiomas" / idioma / "plantillas"
    NOMBRE = T["nombre"]


def archivo_de(ruta):
    """Un archivo del paquete, en el idioma elegido: el programa es común."""
    return PIEZAS / ruta if not ruta.startswith("plantillas/") else PLANTILLAS / ruta.removeprefix("plantillas/")


def fecha_version():
    """La fecha de la versión actual, que es la primera de las novedades."""
    m = re.search(r"^## (.*?) \((.+)\)$", leer("novedades")[1], re.M)
    if VERSION not in m[1].split():
        sys.exit(f"Falta la versión {VERSION} en las novedades ({IDIOMA})")
    return m[2]


def version_nota():
    return T["version_nota"].replace("{VERSION}", VERSION).replace("{FECHA}", fecha_version())


def prompt(clave):
    return T[f"prompt_{clave}"].replace("{ZIP}", f"{URL}memoria-expandida.zip")


ICONOS = {  # Lucide, licencia ISC
    "copiar": '<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
    "hecho": '<path d="M20 6 9 17l-5-5"/>',
    "contraste": '<circle cx="12" cy="12" r="10"/><path d="M12 18a6 6 0 0 0 0-12v12z" fill="currentColor"/>',
    "descargar": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
    "idioma": '<path d="m5 8 6 6"/><path d="m4 14 6-6 2-3"/><path d="M2 5h12"/><path d="M7 2h1"/><path d="m22 22-5-10-5 10"/><path d="M14 18h6"/>',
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
    h = markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists", "attr_list", "toc"],
                          extension_configs={"toc": {"slugify": slug}})
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    h = h.replace("<table>", '<div class="tabla" tabindex="0" role="region" aria-label="' + T["tabla"] + '"><table>').replace("</table>", "</table></div>")
    return re.sub(r"<pre>", '<pre tabindex="0">', h)


def slug(texto, separador="-"):
    texto = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", separador, texto).strip(separador)


def boton_copiar(ident):
    return (f'<button type="button" class="copiar solo-js" data-copiar="{ident}" data-copiado="{T["copiado"]}" data-error="{T["no_copiado"]}">'
            f'{icono("copiar")}{icono("hecho")}<span>{T["copiar"]}</span></button>')


def caja_prompt(clave):
    return (f'<div class="prompt"><div class="prompt-cab"><h2>{T["prompt"]}</h2>{boton_copiar(clave)}</div>'
            f'<p id="{clave}">{html.escape(prompt(clave))}</p></div>')


def caja_version():
    """La última versión y la pregunta para saber si es la que se tiene."""
    return (f'<div class="version"><p class="nota">{version_nota()}</p>'
            f'<p class="pregunta"><span id="pregunta-version">{T["version_pregunta"]}</span>{boton_copiar("pregunta-version")}</p></div>')


def dos_opciones():
    """La portada: montarla por primera vez o actualizar la que ya hay. Se elige sin JavaScript."""
    claves = ("montar", "actualizar")
    botones = "".join(f'<label><input type="radio" name="opcion" id="elige-{c}"{" checked" if c == "montar" else ""}><span>{T[c]}</span></label>' for c in claves)
    cajas = "".join(f'<div class="opcion opcion-{c}">{caja_prompt(c)}<p class="nota">{T[c + "_nota"]}</p>{caja_version() if c == "actualizar" else ""}</div>' for c in claves)
    return (f'<div class="opciones"><fieldset class="elegir"><legend class="oculto">{T["elegir"]}</legend>{botones}</fieldset>'
            f'<div class="cajas">{cajas}</div></div>')


def dibujo_capas():
    nombres = [c for c in T["capas"] if c != "repaso"]
    capas = "".join(f'<li><a class="capa capa-{n}" href="{c}.html"><strong>{T["capas"][c][0]}</strong><span>{T["capas"][c][1]}</span></a></li>'
                    for n, c in enumerate(nombres, 1))
    return (f'<div class="capas"><ol aria-label="{T["capas_aria"]}">{capas}</ol>'
            '<a class="repasa" href="repaso.html"><svg viewBox="0 0 40 200" preserveAspectRatio="none" aria-hidden="true">'
            '<path d="M4,186 C44,150 44,50 10,18" vector-effect="non-scaling-stroke"/></svg>'
            '<span class="punta" aria-hidden="true"></span>'
            f'<span class="repasa-texto"><strong>{T["capas"]["repaso"][0]}</strong><span>{T["capas"]["repaso"][1]}</span></span></a></div>')


def portatil(color, boca, sitio=""):
    """Un portátil con cara, despierto y mirando hacia la memoria."""
    ojos = "".join(f'<ellipse cx="{x}" cy="-190" rx="31" ry="37" fill="#fff"/><circle cx="{x}" cy="-202" r="18" fill="#1b2047"/>' for x in (-66, 66))
    return (f'<g{sitio}><rect x="-210" y="-306" width="420" height="270" rx="16" fill="#5b6273" stroke="#aeb6c8" stroke-width="4"/>'
            f'<rect x="-194" y="-290" width="388" height="242" rx="6" fill="{color}"/>{ojos}<path d="{boca}" stroke="#fff" stroke-linecap="round" fill="none" stroke-width="14"/>'
            '<path d="M-250,-36L250,-36L280,-8Q282,0 272,0L-272,0Q-282,0 -280,-8Z" fill="var(--teclado)"/><rect x="-40" y="-34" width="80" height="8" rx="4" fill="#6b7284"/></g>')


def grupo(color):
    """De cada agente puede haber varios trabajando a la vez: dos detrás y uno delante."""
    sonrie, medio = "M-40,-118q40,40 80,0", "M-28,-110q28,20 56,0"
    return ('<svg class="grupo" viewBox="-464 -520 928 524" aria-hidden="true">'
            + portatil(color, medio, ' transform="translate(-232,-268) scale(.8)"') + portatil(color, sonrie, ' transform="translate(232,-268) scale(.8)"')
            + portatil(color, sonrie) + "</svg>")


VAIVEN = '<svg class="vaiven" viewBox="0 0 24 52" aria-hidden="true"><path d="M12 7V45M5 13l7-8 7 8M5 39l7 8 7-8"/></svg>'
AGENTES = "".join(f"<li>{VAIVEN}{grupo(c)}<span>{n}</span></li>" for n, c in (
    ("Claude Code", "#5a3fb5"), ("Codex", "#3553b5"), ("Antigravity", "#23749c")))
# Las cuatro capas, cada una más ancha que la anterior, como en el dibujo de la portada.
MARCA = ('<svg class="marca" viewBox="0 0 32 32" aria-hidden="true">' + "".join(
    f'<rect x="{16 - a / 2:g}" y="{y}" width="{a}" height="5.6" rx="2" fill="{c}"/>'
    for a, y, c in ((15, 2.5, "#f0a500"), (20, 9.7, "#3b7bf0"), (25, 16.9, "#22a657"), (30, 24.1, "#8a90a3"))) + "</svg>")


def ruta_en(idioma, archivo):
    """La misma página en otro idioma, desde la actual."""
    return (BASE + ("" if idioma == "es" else f"{idioma}/") + archivo) or "./"


def externos(h):
    return re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)


def actual(si, valor="page"):
    return f' aria-current="{valor}"' if si else ""


def plantilla(nombre, titulo, resumen, cuerpo, clase=""):
    archivo = "" if nombre == "index" else f"{nombre}.html"
    grupo = "como-funciona" if nombre in TEMAS else nombre
    enlaces = "".join(f'<li><a href="{p}.html"{actual(p == grupo, "page" if p == nombre else "true")}>{t}</a></li>' for p, t in T["menu"].items())
    idiomas = "".join(f'<li><a href="{ruta_en(i, archivo)}" hreflang="{i}" lang="{i}" data-idioma="{i}"{actual(i == IDIOMA, "true")}>{TEXTOS[i]["idioma"]}</a></li>' for i in IDIOMAS)
    alternas = "\n".join(f'<link rel="alternate" hreflang="{i}" href="{RAIZ_URL}{"" if i == "es" else i + "/"}{archivo}">' for i in IDIOMAS)
    pie = T["pie_enlaces"]
    imagen = f"recursos/og-{IDIOMA}.png"
    pestana = f"{NOMBRE}. {T['lema']}" if nombre == "index" else f"{titulo} | {NOMBRE}"
    # En la portada en castellano, la primera vez se va al idioma del navegador; después, al último elegido.
    salto = ""
    if nombre == "index" and IDIOMA == "es":
        salto = ('<script>(function(){var v=["ca","gl","eu","en"],g=null;try{g=localStorage.getItem("memoria-expandida:idioma")}catch(e){}'
                 'if(document.referrer.indexOf(location.origin+location.pathname)===0)return;'
                 'if(!g){var n=(navigator.languages||[navigator.language||"es"]).map(function(x){return x.slice(0,2).toLowerCase()});'
                 'g=n.filter(function(x){return x==="es"||v.indexOf(x)>=0})[0]||"en"}'
                 'if(v.indexOf(g)>=0)location.replace(g+"/"+location.hash)})()</script>\n')
    return f"""<!doctype html>
<html lang="{IDIOMA}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{salto}<title>{pestana}</title>
<meta name="description" content="{html.escape(resumen)}">
<link rel="canonical" href="{URL}{archivo}">
{alternas}
<link rel="alternate" hreflang="x-default" href="{RAIZ_URL}{archivo}">
<link rel="alternate" type="text/markdown" href="{nombre}.md" title="{pie['md']}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NOMBRE}">
<meta property="og:locale" content="{IDIOMAS[IDIOMA]}">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(resumen)}">
<meta property="og:url" content="{URL}{archivo}">
<meta property="og:image" content="{RAIZ_URL}{imagen}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(T['og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{BASE}recursos/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{BASE}recursos/fuentes/nunito-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{BASE}recursos/estilos.css">
<script>(function(d){{d.classList.add("js");var t=null,k="memoria-expandida:tema";try{{var n=performance.getEntriesByType("navigation")[0];if(document.referrer.indexOf(location.origin+"/")!==0||n&&n.type==="reload")sessionStorage.removeItem(k);t=sessionStorage.getItem(k)}}catch(e){{}}d.dataset.theme=t||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")}})(document.documentElement)</script>
<script src="{BASE}recursos/web.js" defer></script>
</head>
<body class="{clase}">
<a class="saltar" href="#contenido">{T['saltar']}</a>
<header class="cabecera"><div class="ancho">
<a class="sitio" href="./">{MARCA}<span>{NOMBRE}</span></a>
<nav aria-label="{T['secciones']}"><ul>{enlaces}</ul></nav>
<div class="ajustes"><details class="idiomas"><summary aria-label="{T['cambiar_idioma']}" title="{T['cambiar_idioma']}">{icono("idioma")}</summary><ul>{idiomas}</ul></details>
<button type="button" class="tema solo-js" aria-label="{T['cambiar_tema']}" title="{T['cambiar_tema']}">{icono("contraste")}</button></div>
</div></header>
<main id="contenido">
{cuerpo}
</main>
<footer><div class="ancho">
<p>{externos(T['pie'])}</p>
<ul><li><a href="novedades.html">{pie['novedades'].replace('{VERSION}', VERSION)}</a></li><li><a href="creditos.html">{pie['creditos']}</a></li><li><a href="privacidad.html">{pie['privacidad']}</a></li><li><a href="{nombre}.md">{pie['md']}</a></li></ul>
</div></footer>
</body>
</html>
"""


def portada():
    bloques = "\n".join(f"<div><h2>{t}</h2><p>{p}</p></div>" for t, p in T["portada_bloques"]).replace("{VERSION}", VERSION)
    return plantilla("index", NOMBRE, T["resumen"], f"""<section class="cielo"><div class="ancho portada">
<div class="presenta">
<h1>{NOMBRE}</h1>
<p class="lema">{T['lema']}</p>
<p>{T['resumen']}</p>
{dos_opciones()}
</div>
<div class="comparten"><div class="nube">{dibujo_capas()}</div><ul class="agentes">{AGENTES}</ul></div>
</div></section>
<section class="ancho trio">
{bloques}
</section>""", "inicio")


def lista_piezas():
    salida = [f'<p><a class="boton" href="memoria-expandida.zip" download>{icono("descargar")}{T["descargar_todo"]}</a></p>']
    for grupo, archivos in T["archivos"]:
        salida.append(f'<h2 id="{slug(grupo)}">{grupo}</h2>')
        for ruta, desc in archivos.items():
            nombre = ruta.removeprefix("plantillas/")
            texto = archivo_de(ruta).read_text(encoding="utf-8")
            ident = slug(nombre)
            salida.append(f'<details class="pieza" id="{ident}"><summary><code>{nombre}</code><span>{desc}</span></summary>'
                          f'<div class="pieza-cuerpo"><p class="acciones">{boton_copiar("t-" + ident)}'
                          f'<a class="boton discreto" href="piezas/{ruta}" download>{icono("descargar")}{T["descargar"]}</a></p>'
                          f'<pre tabindex="0" id="t-{ident}">{html.escape(texto)}</pre></div></details>')
    return "\n".join(salida)


def montaje_plegado():
    _, texto = leer("montaje-ia")
    cuerpo = re.sub(r"<(/?)h(\d)", lambda m: f"<{m[1]}h{min(int(m[2]) + 1, 6)}", a_html(texto.split("\n", 1)[1]))
    return (f'<details class="pieza"><summary><code>MONTAJE.md</code><span>{T["montaje_desc"]}</span></summary>'
            f'<div class="pieza-cuerpo texto-ia"><p class="acciones"><a class="boton discreto" href="montaje-ia.md" download="MONTAJE.md">{icono("descargar")}{T["descargar"]}</a></p>{cuerpo}</div></details>')


def pagina(nombre):
    datos, texto = leer(nombre)
    cuerpo = a_html(texto)
    for marca, contenido in {"capas": lambda: f'<div class="nube">{dibujo_capas()}</div>',
                             "prompt-montar": lambda: caja_prompt("montar"), "prompt-actualizar": lambda: caja_prompt("actualizar"),
                             "version": caja_version,
                             "montaje-ia": montaje_plegado, "piezas": lista_piezas}.items():
        if f"<!-- {marca} -->" in cuerpo:
            cuerpo = cuerpo.replace(f"<!-- {marca} -->", contenido())
    titulo = datos["titulo"]
    articulo = f'<article class="texto"><h1>{titulo}</h1>\n{cuerpo}'
    if nombre in TEMAS:
        i = TEMAS.index(nombre)
        lado = "".join(f'<li><a href="{p}.html"{actual(p == nombre)}>{t}</a></li>' for p, t in T["temas"].items())
        pasos = ""
        if i:
            pasos += f'<a class="paso" rel="prev" href="{TEMAS[i-1]}.html">{icono("anterior")}{T["temas"][TEMAS[i-1]]}</a>'
        if i + 1 < len(TEMAS):
            pasos += f'<a class="paso sig" rel="next" href="{TEMAS[i+1]}.html">{T["temas"][TEMAS[i+1]]}{icono("siguiente")}</a>'
        cuerpo = (f'<div class="ancho con-lado"><nav class="lado" aria-label="{T["menu"]["como-funciona"]}"><ul>{lado}</ul></nav>'
                  f'<details class="temas"><summary>{T["temas_rotulo"]}</summary><ul>{lado}</ul></details>'
                  f'{articulo}<nav class="pasos" aria-label="{T["pasos_aria"]}">{pasos}</nav></article></div>')
    else:
        cuerpo = f'<div class="ancho">{articulo}</article></div>'
    return plantilla(nombre, titulo, datos["resumen"], cuerpo)


# ------------------------------------------------------------- Markdown y paquete
def en_markdown(nombre):
    """La página en Markdown, para la web: los enlaces llevan a los demás .md."""
    datos, texto = leer(nombre)
    if not datos:
        return texto
    capas = "\n".join(f"{n}. **{t}.** {d}." for n, (t, d) in enumerate((v for c, v in T["capas"].items() if c != "repaso"), 1))
    piezas = "\n\n".join(f"## {g}\n\n" + "\n".join(f"- [{r.removeprefix('plantillas/')}](piezas/{r}): {d}" for r, d in a.items()) for g, a in T["archivos"])
    for marca, contenido in {
        "capas": f"{capas}\n\n{T['capas_repaso_md']}",
        "prompt-montar": f"```\n{prompt('montar')}\n```", "prompt-actualizar": f"```\n{prompt('actualizar')}\n```",
        "version": f"{version_nota()}\n\n```\n{T['version_pregunta']}\n```",
        "montaje-ia": T["montaje_md"], "piezas": f"{T['todo_junto_md']}\n\n{piezas}"}.items():
        texto = texto.replace(f"<!-- {marca} -->", contenido)
    texto = re.sub(r"\]\(([\w-]+)\.html(?:#[\w-]+)?\)", r"](\1.md)", texto).strip()
    texto = re.sub(r" \{#[\w-]+\}$", "", texto, flags=re.M)
    return f"# {datos['titulo']}\n\n{texto}\n"


def indice_ia():
    temas = "\n".join(f"- [{leer(p)[0]['titulo']}]({URL}{p}.md): {leer(p)[0]['resumen']}" for p in TEMAS)
    otros = "\n".join(f"- [{TEXTOS[i]['idioma']}]({RAIZ_URL}{'' if i == 'es' else i + '/'}index.md)" for i in IDIOMAS if i != IDIOMA)
    cuerpo = "\n".join(T["indice_ia"])
    for clave, valor in {"{URL}": URL, "{REPO}": REPO, "{TEMAS}": temas, "{IDIOMAS}": otros}.items():
        cuerpo = cuerpo.replace(clave, valor)
    version = T["indice_ia_version"].replace("{VERSION}", VERSION)
    return f"# {NOMBRE}\n\n> {T['lema']}. {T['resumen']} {version}\n\n{cuerpo}\n"


def en_paquete(nombre, carpeta=""):
    """La misma página para el paquete, donde las carpetas son otras."""
    arriba = "" if carpeta else "../"
    cambios = {"montaje-ia.md": "MONTAJE.md", "montaje.md": "ACTUALIZAR.md" if nombre == "novedades" else "MONTAJE.md", "novedades.md": "NOVEDADES.md", "piezas.md": "piezas"}
    return re.sub(r"\]\(([\w-]+\.md)\)", lambda m: f"]({arriba + cambios[m[1]] if m[1] in cambios else carpeta + m[1]})", en_markdown(nombre))


def archivos_de_piezas():
    """{ruta: texto} del programa y las plantillas, en el idioma elegido."""
    rutas = ["memoria.py"] + [f"plantillas/{r.relative_to(PLANTILLAS).as_posix()}" for r in sorted(PLANTILLAS.rglob("*")) if r.is_file()]
    return {r: archivo_de(r).read_text(encoding="utf-8") for r in rutas}


def paquete():
    archivos = {
        "LEEME.md": "\n".join(T["leeme_paquete"]).replace("{VERSION}", VERSION) + "\n",
        "MONTAJE.md": leer("montaje-ia")[1], "ACTUALIZAR.md": leer("actualizar-ia")[1],
        "NOVEDADES.md": en_paquete("novedades", "explicacion/"),
        "LICENSE": (RAIZ / "LICENSE").read_text(encoding="utf-8"),
        "LICENSE-CONTENIDOS": (RAIZ / "LICENSE-CONTENIDOS").read_text(encoding="utf-8"),
    }
    archivos.update({f"explicacion/{p}.md": en_paquete(p) for p in TEMAS})
    archivos.update({f"piezas/{r}": t for r, t in archivos_de_piezas().items()})
    with zipfile.ZipFile(SITIO / "memoria-expandida.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, texto in archivos.items():
            info = zipfile.ZipInfo(nombre, FECHA_ZIP)
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, texto)


def enlaces_rotos():
    """Enlaces internos que no llevan a ningún archivo del sitio."""
    rotos = []
    for r in [x for x in RAIZ_SITIO.rglob("*") if x.suffix in (".html", ".md") and "piezas" not in x.parts]:
        texto = r.read_text(encoding="utf-8")
        patron = r'(?:href|src)="([^"]+)"' if r.suffix == ".html" else r"\]\(([^)\s]+)\)"
        for destino in re.findall(patron, texto):
            if re.match(r"(https?:|mailto:)", destino):
                continue
            camino, _, ancla = destino.partition("#")
            final = r.parent / camino if camino else r
            final = final / "index.html" if final.is_dir() and r.suffix == ".html" else final
            if not final.exists() or (ancla and final.suffix == ".html" and f'id="{ancla}"' not in final.read_text(encoding="utf-8")):
                rotos.append(f"{r.relative_to(RAIZ_SITIO)} → {destino}")
    return rotos


def generar(idioma):
    elegir_idioma(idioma)
    SITIO.mkdir(exist_ok=True)
    for ruta, texto in archivos_de_piezas().items():
        destino = SITIO / "piezas" / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
    (SITIO / "index.html").write_text(portada(), encoding="utf-8")
    (SITIO / "index.md").write_text(indice_ia(), encoding="utf-8")
    for p in PAGINAS:
        (SITIO / f"{p}.html").write_text(pagina(p), encoding="utf-8")
        (SITIO / f"{p}.md").write_text(en_markdown(p), encoding="utf-8")
    for p in ("montaje-ia", "actualizar-ia"):
        (SITIO / f"{p}.md").write_text(leer(p)[1], encoding="utf-8")
    paquete()


def main():
    shutil.rmtree(RAIZ_SITIO, ignore_errors=True)
    shutil.copytree(RAIZ / "recursos", RAIZ_SITIO / "recursos")
    for idioma in IDIOMAS:
        generar(idioma)
    shutil.copy(RAIZ_SITIO / "index.md", RAIZ_SITIO / "llms.txt")
    # Lo lee memoria.py en cada ordenador para saber si hay una versión nueva: no cambiar la ruta ni el formato (ADR 5).
    (RAIZ_SITIO / "version.json").write_text(json.dumps({"version": VERSION}) + "\n", encoding="utf-8")
    (RAIZ_SITIO / ".nojekyll").touch()
    direcciones = "".join(f"<url><loc>{RAIZ_URL}{'' if i == 'es' else i + '/'}{'' if p == 'index' else p + '.html'}</loc></url>" for i in IDIOMAS for p in ["index", *PAGINAS])
    (RAIZ_SITIO / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{direcciones}</urlset>', encoding="utf-8")
    rotos = enlaces_rotos()
    if rotos:
        sys.exit("Enlaces rotos:\n" + "\n".join(rotos))
    print(f"{(len(PAGINAS) + 1) * len(IDIOMAS)} páginas en {RAIZ_SITIO}")


if __name__ == "__main__":
    main()
