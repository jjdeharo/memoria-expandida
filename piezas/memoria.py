#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Memoria expandida · © 2026 Juan José de Haro · https://jjdeharo.github.io/memoria-expandida/
"""Memoria expandida: memoria en capas compartida por los agentes de IA del ordenador.

Órdenes:
  crear CARPETA     crea la carpeta de la memoria con sus plantillas (no pisa nada)
  conectar          hace que Claude Code, Codex y Antigravity lean la memoria
  desconectar       deshace lo anterior
  buscar PALABRAS   busca en las conversaciones con todos los agentes
  pendientes        dice qué tareas pendientes toca recordar
  repaso            hace el repaso diario, si hoy toca
  version           dice si hay una versión más nueva en la web
  comprobar         revisa que todo funciona

Necesita Python 3.9 o posterior y nada más. No envía nada de la persona a ningún
sitio: antes del repaso mira si hay conexión, una vez por semana lee en la web el
número de la última versión («avisar_de_versiones» en configuracion.json), y lo
único que sale del ordenador es lo que lee el agente del repaso, igual que en
cualquier otra sesión con él.

Menos «crear», todas se ejecutan con la copia de este archivo que está dentro de
la carpeta de la memoria. «memoria.py ORDEN --help» explica cada una.
"""
import argparse
import csv
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

VERSION = "1.1"
WEB = "https://jjdeharo.github.io/memoria-expandida/"
AQUI = Path(__file__).resolve().parent          # la carpeta de la memoria, una vez creada
CASA = Path.home()
CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or CASA / ".claude")
CODEX = Path(os.environ.get("CODEX_HOME") or CASA / ".codex")
GEMINI = CASA / ".gemini"                       # aquí guarda sus cosas Antigravity
DATOS = AQUI / "datos"                          # lo que se regenera solo
PROPUESTAS = AQUI / "propuestas"
PENDIENTES = AQUI / "pendientes"
CONFIG = AQUI / "configuracion.json"
PERFIL = AQUI / "perfil"
PRIMERA_LINEA_REPASO = "[memoria-expandida: repaso diario]"
POR_RELLENAR = "<!-- rellenar -->"           # marcas de las plantillas, iguales en todos los idiomas

CONFIG_DE_SERIE = {
    "version": VERSION,
    "notas": "notas",               # carpeta de las notas (su índice es MEMORY.md)
    "proyectos": [],                # carpetas donde están los proyectos
    "agente_del_repaso": "",        # claude, codex o antigravity
    "programa_del_agente": "",      # su ruta completa, para el programador de tareas
    "modelo": "",                   # vacío: el que use el agente de serie
    "hora_de_corte": 3,             # a qué hora empieza el día del repaso
    "minutos_maximos": 45,
    "avisar_de_versiones": True,    # mirar cada semana en la web si hay una versión nueva
    # [tope, objetivo] en palabras: al pasar del tope se recorta hasta el objetivo
    "topes": {"nucleo": [6500, 5500], "anexo": [2000, 1600], "indice": [1000, 800], "bandeja": 800},
}


def configuracion():
    if not CONFIG.exists():
        sys.exit(f"Aquí no está la memoria ({AQUI}). Primero: memoria.py crear CARPETA")
    datos = dict(CONFIG_DE_SERIE)
    datos.update(json.loads(CONFIG.read_text(encoding="utf-8")))
    return datos


def carpeta_notas(conf):
    return (AQUI / Path(conf["notas"]).expanduser()).resolve()


def palabras(ruta):
    try:
        return len(Path(ruta).read_text(encoding="utf-8").split())
    except OSError:
        return 0


# ---------------------------------------------------------------- conversaciones
# Cada lector devuelve (agente, carpeta, sesión, turnos) o None si la sesión no la
# abrió la persona. Un turno es [fecha UTC, lo que escribió, lo que respondió el agente].

def limpio(texto):
    return re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", texto or "")).strip()


def a_utc(marca):
    """Segundos o fecha ISO en UTC → «AAAA-MM-DDTHH:MM:SS»."""
    if isinstance(marca, (int, float)):
        return datetime.fromtimestamp(marca, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    return (marca or "")[:19]


def a_local(iso):
    try:
        return datetime.fromisoformat(iso).replace(tzinfo=timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return iso[:16]


class Turnos:
    def __init__(self):
        self.lista = []

    def persona(self, fecha, texto):
        # Lo que empieza por «<» lo añade el programa (avisos, órdenes), no la persona.
        if texto and not texto.startswith(("<", "# AGENTS.md", PRIMERA_LINEA_REPASO)):
            self.lista.append([fecha, texto, ""])

    def agente(self, texto):
        if texto and self.lista:
            self.lista[-1][2] = (self.lista[-1][2] + "\n\n" + texto).strip()


def descomprimir(ruta):
    if sys.version_info >= (3, 14):
        from compression import zstd
        return zstd.decompress(ruta.read_bytes())
    if not shutil.which("zstd"):
        raise RuntimeError("está comprimida: hace falta Python 3.14 o el programa zstd")
    return subprocess.run(["zstd", "-dcq", str(ruta)], capture_output=True, check=True).stdout


def lineas_json(ruta):
    if ruta.suffix == ".zst":            # Codex comprime las sesiones antiguas
        crudo = descomprimir(ruta)
        filas = crudo.decode("utf-8", "ignore").splitlines()
    else:
        filas = ruta.read_text(encoding="utf-8", errors="ignore").splitlines()
    for fila in filas:
        try:
            dato = json.loads(fila)
        except ValueError:
            continue
        if isinstance(dato, dict):
            yield dato


def texto_claude(contenido):
    if isinstance(contenido, list):
        contenido = "\n".join(x.get("text", "") for x in contenido if isinstance(x, dict) and x.get("type") == "text")
    return limpio(contenido) if isinstance(contenido, str) else ""


def leer_claude(ruta):
    turnos, origen, carpeta = Turnos(), "", ""
    for d in lineas_json(ruta):
        origen = origen or d.get("entrypoint") or ""
        carpeta = d.get("cwd") or carpeta
        if d.get("isSidechain") or d.get("isMeta") or d.get("isCompactSummary"):
            continue
        mensaje = d.get("message") or {}
        if d.get("type") == "assistant":
            turnos.agente(texto_claude(mensaje.get("content")))
        elif d.get("type") == "user":
            turnos.persona(a_utc(d.get("timestamp")), texto_claude(mensaje.get("content")))
        elif d.get("type") == "attachment":      # lo que se escribe mientras el agente trabaja
            a = d.get("attachment") or {}
            if a.get("type") == "queued_command" and (a.get("origin") or {}).get("kind", "human") == "human":
                turnos.persona(a_utc(d.get("timestamp")), texto_claude(a.get("prompt")))
    if origen.startswith("sdk"):                 # sesiones que lanza un programa
        return None
    return "claude", carpeta or ruta.parent.name, ruta.stem, turnos.lista


def leer_codex(ruta):
    turnos, origen, carpeta = Turnos(), "", ""
    for d in lineas_json(ruta):
        p = d.get("payload") or {}
        if d.get("type") == "session_meta":
            origen = f'{p.get("originator") or ""} {p.get("source") or ""}'
        if d.get("type") in ("session_meta", "turn_context"):
            carpeta = p.get("cwd") or carpeta
        if d.get("type") != "response_item" or p.get("type") != "message":
            continue
        texto = limpio("\n".join(x.get("text", "") for x in p.get("content") or [] if isinstance(x, dict)))
        if p.get("role") == "assistant":
            turnos.agente(texto)
        elif p.get("role") == "user":
            turnos.persona(a_utc(d.get("timestamp")), texto)
    if "exec" in origen:
        return None
    return "codex", carpeta, re.sub(r"\.jsonl(\.zst)?$", "", ruta.name), turnos.lista


# Antigravity guarda cada conversación en una base SQLite con los mensajes en
# protobuf, sin documentar. Los números de campo se han sacado mirando los datos.
def _numero(b, i):
    r = s = 0
    while True:
        x = b[i]
        i += 1
        r |= (x & 0x7F) << s
        s += 7
        if x < 0x80:
            return r, i


def _campos(b):
    salida, i = {}, 0
    try:
        while i < len(b):
            clave, i = _numero(b, i)
            campo, tipo = clave >> 3, clave & 7
            if tipo == 0:
                v, i = _numero(b, i)
            elif tipo == 1:
                v, i = b[i:i + 8], i + 8
            elif tipo == 5:
                v, i = b[i:i + 4], i + 4
            elif tipo == 2:
                n, i = _numero(b, i)
                v, i = b[i:i + n], i + n
            else:
                break
            salida.setdefault(campo, []).append(v)
    except (IndexError, ValueError):
        pass
    return salida


def _cadena(b, *camino):
    for campo in camino:
        valores = _campos(b).get(campo)
        if not valores or not isinstance(valores[0], bytes):
            return ""
        b = valores[0]
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return ""


def leer_antigravity(ruta):
    turnos, carpeta = Turnos(), ""
    con = sqlite3.connect(f"{ruta.as_uri()}?mode=ro", uri=True)
    try:
        filas = con.execute("select step_type, metadata, step_payload from steps order by idx").fetchall()
    finally:
        con.close()
    for tipo, meta, carga in filas:
        carga = carga or b""
        if tipo == 14:                           # lo que escribe la persona
            fecha = _campos(meta or b"").get(1, [b""])[0]
            segundos = _campos(fecha).get(1, [0])[0] if isinstance(fecha, bytes) else 0
            carpeta = carpeta or _cadena(carga, 19, 12, 12).replace("file://", "")
            turnos.persona(a_utc(segundos) if isinstance(segundos, int) and segundos else "", limpio(_cadena(carga, 19, 2)))
        elif tipo == 15:                         # lo que responde el agente
            turnos.agente(limpio(_cadena(carga, 20, 1)))
    return "antigravity", carpeta, ruta.stem, turnos.lista


def archivos_de_conversaciones():
    for r in CLAUDE.glob("projects/*/*.jsonl"):
        yield r, leer_claude
    for patron in ("sessions/*/*/*/*.jsonl", "sessions/*/*/*/*.jsonl.zst"):
        for r in CODEX.glob(patron):
            yield r, leer_codex
    # La consola, el programa de escritorio y el editor usan carpetas distintas.
    for r in GEMINI.glob("antigravity*/conversations/*.db"):
        if "backup" not in r.parts[-3]:
            yield r, leer_antigravity


# ------------------------------------------------------------------------ buscar
VERSION_INDICE = "1"


def abrir_indice():
    DATOS.mkdir(exist_ok=True)
    con = sqlite3.connect(DATOS / "indice.db", timeout=60)
    con.execute("create table if not exists ajustes (clave text primary key, valor text)")
    v = con.execute("select valor from ajustes where clave='version'").fetchone()
    if not v or v[0] != VERSION_INDICE:
        con.executescript("drop table if exists archivos; drop table if exists turnos;")
        con.execute("insert or replace into ajustes values ('version', ?)", (VERSION_INDICE,))
    con.execute("create table if not exists archivos (ruta text primary key, firma text)")
    con.execute("create virtual table if not exists turnos using fts5(persona, respuesta, agente unindexed,"
                " carpeta unindexed, sesion unindexed, fecha unindexed, ruta unindexed, orden unindexed,"
                " tokenize='unicode61 remove_diacritics 2')")
    return con


def poner_al_dia(con):
    """Lee solo los archivos nuevos o cambiados. Devuelve cuántos no se han podido leer."""
    conocidos = dict(con.execute("select ruta, firma from archivos"))
    vistos, fallos = set(), []
    for ruta, lector in archivos_de_conversaciones():
        clave = str(ruta)
        vistos.add(clave)
        try:
            st = ruta.stat()
            firma = f"{st.st_mtime_ns}:{st.st_size}"
            if conocidos.get(clave) == firma:
                continue
            leido = lector(ruta)
        except Exception as e:                   # un archivo raro no para el resto
            fallos.append(f"{ruta}: {e}")
            continue
        con.execute("delete from turnos where ruta = ?", (clave,))
        if leido:
            agente, carpeta, sesion, turnos = leido
            con.executemany("insert into turnos values (?,?,?,?,?,?,?,?)",
                            [(p, r[:12000], agente, carpeta, sesion, f, clave, n) for n, (f, p, r) in enumerate(turnos)])
        con.execute("insert or replace into archivos values (?, ?)", (clave, firma))
    for clave in set(conocidos) - vistos:
        con.execute("delete from turnos where ruta = ?", (clave,))
        con.execute("delete from archivos where ruta = ?", (clave,))
    con.commit()
    return fallos


def consulta(trozos, alguna):
    """Cada palabra vale como comienzo de palabra; lo que va entre comillas, tal cual."""
    terminos = []
    for p in re.findall(r'"[^"]+"|\S+', " ".join(trozos)):
        if p.startswith('"') and len(p) > 2:
            terminos.append(p)
        else:
            terminos += [f'"{w}"*' for w in re.sub(r'["*^():{}\-+]', " ", p).split()]
    return (" OR " if alguna else " ").join(terminos)


def recorta(texto, n=600):
    texto = texto.replace("\n", " ")
    return texto if len(texto) <= n else texto[:n].rsplit(" ", 1)[0] + " […]"


def orden_buscar(a):
    configuracion()
    con = abrir_indice()
    if not con.execute("select 1 from archivos limit 1").fetchone():
        print("Es la primera búsqueda: se leen todas las conversaciones y puede tardar unos minutos.", file=sys.stderr)
    fallos = poner_al_dia(con)
    if fallos:
        print(f"aviso: no se han podido leer {len(fallos)} conversaciones; la primera, {fallos[0]}", file=sys.stderr)
    if a.sesion:
        filas = con.execute("select agente, carpeta, sesion, fecha, persona, respuesta from turnos"
                            " where substr(sesion, 1, ?) = ? order by sesion, cast(orden as integer)",
                            (len(a.sesion), a.sesion)).fetchall()
        if not filas:
            sys.exit("No hay ninguna sesión con ese identificador.")
        print(f"# {filas[0][0]} · {filas[0][1]} · sesión {filas[0][2]}\n")
        for _, _, _, fecha, p, r in filas:
            print(f"[{a_local(fecha)}] PERSONA: {p}\n\nAGENTE: {r}\n")
        return
    q = consulta(a.palabras, a.o)
    if not q:
        sys.exit("Falta qué buscar.")
    if a.solo_persona:
        q = f"persona : ({q})"
    sql, valores = ("select agente, carpeta, sesion, fecha, persona, respuesta,"
                    " snippet(turnos, 1, char(2), char(3), ' […] ', 40) from turnos where turnos match ?"), [q]
    def limite(dia, sumar=0):
        d = datetime.fromisoformat(dia) + timedelta(days=sumar)
        return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    if a.desde:
        sql += " and fecha >= ?"; valores.append(limite(a.desde))
    if a.hasta:
        sql += " and fecha < ?"; valores.append(limite(a.hasta, 1))
    if a.agente:
        sql += " and agente = ?"; valores.append(a.agente)
    if a.proyecto:
        sql += " and instr(lower(carpeta), ?)"; valores.append(a.proyecto.lower())
    sql += (" order by fecha desc" if a.orden_resultados == "fecha" else " order by bm25(turnos, 3.0, 1.0)") + " limit ?"
    filas = con.execute(sql, valores + [a.n]).fetchall()
    if not filas:
        print("Sin resultados.")
    for agente, carpeta, sesion, fecha, p, r, trozo in filas:
        if "\x02" in trozo:                      # el trozo de la respuesta donde está lo buscado
            r = re.sub("[\x02\x03]", "", trozo)
        print(f"── {a_local(fecha)} · {agente} · {carpeta} · sesión {sesion}\nPERSONA: {recorta(p)}")
        print(f"AGENTE: {recorta(r)}\n" if r else "")


# -------------------------------------------------------------------- pendientes
def cabecera(ruta):
    """Los datos «clave: valor» que van entre las dos líneas --- del principio."""
    m = re.match(r"---\r?\n(.*?)\r?\n---", ruta.read_text(encoding="utf-8"), re.S)
    pares = re.findall(r"^\s*([\wáéíóúñ]+):\s*(.+?)\s*$", m.group(1), re.M) if m else []
    return {k: v.strip("\"'") for k, v in pares}


def leer_estado():
    try:
        return json.loads((DATOS / "estado.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def guardar_estado(**cambios):
    DATOS.mkdir(exist_ok=True)
    estado = leer_estado()
    estado.update(cambios)
    (DATOS / "estado.json").write_text(json.dumps(estado, indent=1, ensure_ascii=False), encoding="utf-8")


def orden_pendientes(a):
    """Se ejecuta al empezar cada sesión: lo que escribe lo lee el agente."""
    if os.environ.get("MEMORIA_EXPANDIDA_REPASO"):
        return                                   # el repaso no gasta los avisos del día
    configuracion()
    hoy, ahora = datetime.now().strftime("%Y-%m-%d"), datetime.now().strftime("%Y-%m-%dT%H:%M")
    recordados = leer_estado().get("recordados", {})
    persona, agente = [], []
    for f in sorted(PENDIENTES.glob("*.md")):
        c = cabecera(f)
        if c.get("desde", "") > ahora:
            continue
        linea = f"- {c.get('tarea', f.stem)} (detalle en {f})"
        if c.get("para") == "agente":
            agente.append(linea)
        elif recordados.get(f.name) != hoy:      # a la persona, una vez al día como mucho
            persona.append(linea)
            recordados[f.name] = hoy
    vivos = {f.name for f in PENDIENTES.glob("*.md")}
    guardar_estado(recordados={k: v for k, v in recordados.items() if k in vivos})
    if persona:
        print("Tareas pendientes de la persona. Recuérdaselas en una línea al empezar:\n" + "\n".join(persona))
    if agente:
        print("Tareas pendientes tuyas. Hazlas sin preguntar, cuéntale solo el resultado y borra cada archivo"
              " al terminar:\n" + "\n".join(agente))
    avisar_de_la_version(hoy)


# ---------------------------------------------------------------------- versiones
def numeros(version):
    return tuple(int(n) for n in version.split("."))


def leer_web(ruta):
    """El comienzo de un archivo de la web de Memoria expandida, o nada si no se puede leer."""
    try:
        peticion = urllib.request.Request(WEB + ruta, headers={"User-Agent": "memoria-expandida"})
        with urllib.request.urlopen(peticion, timeout=10) as r:
            return r.read(1000).decode("utf-8")
    except Exception:                            # en Mac, a Python le pueden faltar los certificados: se prueba con curl
        try:
            p = subprocess.run(["curl", "-fsS", "-m", "10", "-A", "memoria-expandida", WEB + ruta], capture_output=True,
                               text=True, timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            return p.stdout[:1000]
        except (OSError, ValueError, subprocess.SubprocessError):
            return ""


def mirar_version():
    """La última versión publicada. De la web solo se toma el número: el agente no lee nada más de ella."""
    m = re.search(r'"version": "(\d{1,4}(?:\.\d{1,4}){1,2})"', leer_web("version.json"))
    # Se vuelve a mirar dentro de una semana; si ha fallado, mañana.
    guardar_estado(version_mirada=time.time() - (0 if m else 6 * 86400), **({"version_web": m[1]} if m else {}))
    return m[1] if m else None


def avisar_de_la_version(hoy):
    """Le dice al agente que hay una versión nueva, una vez al día y hasta que la persona responda."""
    estado = leer_estado()
    nueva = estado.get("version_web", VERSION)
    if (not configuracion()["avisar_de_versiones"] or numeros(nueva) <= numeros(VERSION)
            or estado.get("version_descartada") == nueva or estado.get("version_avisada") == hoy):
        return
    guardar_estado(version_avisada=hoy)
    print(f"Hay una versión nueva de Memoria expandida, la {nueva}, y la instalada es la {VERSION}. Al empezar, díselo a la"
          f" persona en una línea, con lo que cambia para ella ({WEB}novedades.md), y pregúntale si la actualizas. Si dice"
          f" que sí, sigue el apartado sobre poner al día el sistema de {AQUI / 'instrucciones-generales.md'}. Si dice que no, ejecuta"
          f' "{sys.executable}" "{AQUI / "memoria.py"}" version --no-avisar')


def orden_version(a):
    conf = configuracion()
    if a.no_avisar:
        nueva = leer_estado().get("version_web", VERSION)
        guardar_estado(version_descartada=nueva)
        print(f"No se volverá a avisar de la {nueva}. De la siguiente, sí.")
        return
    nueva = mirar_version()
    print(f"Instalada: {VERSION}\nÚltima publicada: {nueva or 'no se ha podido leer en la web'}")
    if nueva and numeros(nueva) > numeros(VERSION):
        print(f"Hay que actualizar para tenerla. Los cambios están en {WEB}novedades.md")
    elif nueva:
        print("Es la última.")
    if not conf["avisar_de_versiones"]:
        print("El aviso de las versiones nuevas está desactivado en configuracion.json.")


# ------------------------------------------------------------------------ repaso
def apuntar(texto):
    DATOS.mkdir(exist_ok=True)
    with open(DATOS / "repaso.log", "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {texto}\n")


def conversaciones_desde(segundos):
    """Lo que ha escrito la persona desde entonces, con el final de lo que le acababan de decir."""
    corte, bloques, fallos = a_utc(segundos), [], []
    for ruta, lector in archivos_de_conversaciones():
        try:
            if ruta.stat().st_mtime < segundos:
                continue
            leido = lector(ruta)
        except Exception as e:
            fallos.append(f"{ruta}: {e}")
            continue
        if not leido:
            continue
        agente, carpeta, sesion, turnos = leido
        lineas, antes = [], ""
        for fecha, p, r in turnos:
            if fecha >= corte:
                if antes:
                    lineas.append(f"   (antes, el agente: «…{recorta(antes[-300:])}»)")
                una_linea = re.sub(r"\s+", " ", p)[:1500]
                lineas.append(f"[{a_local(fecha)}] PERSONA: {una_linea}")
            antes = r
        if lineas:
            bloques.append(f"## {agente} · {carpeta} · sesión {sesion}\n(archivo: {ruta})\n" + "\n".join(lineas))
    return "\n\n".join(bloques), fallos


def entradas_de_la_bandeja():
    try:
        texto = (PERFIL / "entradas.md").read_text(encoding="utf-8")
    except OSError:
        return []
    return re.findall(r"^- \d{4}-\d\d-\d\d .+", texto, re.M)


def medir(conf):
    """[(documento, palabras, tope, objetivo)] de todo lo que leen los agentes."""
    t = conf["topes"]
    filas = [(PERFIL / "nucleo.md", *t["nucleo"])]
    filas += [(r, *t["anexo"]) for r in sorted((PERFIL / "anexos").glob("*.md"))]
    filas.append((carpeta_notas(conf) / "MEMORY.md", *t["indice"]))
    return [(r, palabras(r), tope, objetivo) for r, tope, objetivo in filas if r.exists()]


def texto_medidas(conf, bandeja):
    lineas = ["Palabras de cada documento hoy, con su tope y su objetivo:"]
    for ruta, n, tope, objetivo in medir(conf):
        lineas.append(f"- {ruta}: {n} (tope {tope}, objetivo {objetivo}; "
                      + (f"SE PASA: hay que dejarlo en {objetivo})" if n > tope else "dentro)"))
    n = sum(len(e.split()) for e in bandeja)
    lineas.append(f"- Bandeja: {len(bandeja)} entradas, {n} palabras (si pasa de {conf['topes']['bandeja']},"
                  " se coloca sin esperar a la pasada semanal)")
    lineas.append(f"\nHistorial diario: {DATOS / 'tamanos.csv'}")
    # El agente del repaso no puede listar carpetas: se le da hecho.
    carpetas = [PERFIL, carpeta_notas(conf), PENDIENTES]
    lineas.append("\nArchivos que hay en el perfil, las notas y las tareas:")
    lineas += [f"- {r}" for c in carpetas for r in sorted(c.rglob("*.md"))]
    lineas.append("\nProyectos que hay (los marcados con * tienen AGENTS.md):")
    for p in (Path(x).expanduser() for x in conf["proyectos"]):
        hijos = [p] if (p / "AGENTS.md").exists() else sorted(h for h in p.glob("[!.]*") if h.is_dir())
        lineas += [f"- {h}{' *' if (h / 'AGENTS.md').exists() else ''}" for h in hijos]
    return "\n".join(lineas), n


def apuntar_medidas(conf, hoy, bandeja):
    ruta = DATOS / "tamanos.csv"
    medidas = medir(conf)
    anexos = sum(n for r, n, *_ in medidas if r.parent.name == "anexos")
    nueva = not ruta.exists()
    if not nueva and f"\n{hoy}," in ruta.read_text(encoding="utf-8"):
        return
    with open(ruta, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nueva:
            w.writerow(["fecha", "nucleo", "anexos", "bandeja", "archivo", "indice"])
        w.writerow([hoy, palabras(PERFIL / "nucleo.md"), anexos, bandeja, palabras(PERFIL / "archivo.md"),
                    palabras(carpeta_notas(conf) / "MEMORY.md")])


def que_toca_del_perfil(conf, estado, semana, bandeja):
    """(instrucción para el repaso, si es la pasada semanal)."""
    if estado.get("ultima_pasada") != semana:
        return "HOY TOCA la pasada semanal del perfil: haz el punto 6 entero.", True
    if bandeja > conf["topes"]["bandeja"]:
        return ("Hoy toca SOLO COLOCAR, porque la bandeja está llena y la pasada de esta semana ya se hizo: del punto 6"
                " haz el primer apartado (integrar la bandeja) solo con las entradas que se colocan añadiendo, sin tocar el texto que ya"
                " hay, y los traslados que hagan falta. Ni fusiones ni retiradas."), False
    return "Hoy no toca: sáltate el punto 6 y no propongas cambios en el núcleo ni en los anexos.", False


def orden_del_agente(conf, salida):
    """La orden que lanza al agente del repaso, que solo puede leer. El prompt va por la entrada."""
    agente = conf["agente_del_repaso"]
    nombre = {"claude": "claude", "codex": "codex", "antigravity": "agy"}.get(agente)
    if not nombre:
        sys.exit("Falta «agente_del_repaso» en configuracion.json: claude, codex o antigravity.")
    programa = conf["programa_del_agente"] or shutil.which(nombre)
    if not programa or not shutil.which(programa):
        sys.exit(f"No se encuentra el programa «{nombre}». Su ruta completa va en «programa_del_agente».")
    modelo = ["--model", conf["modelo"]] if conf["modelo"] else []
    if agente == "claude":
        return [programa, "-p", *modelo, "--no-session-persistence", "--strict-mcp-config",
                "--tools", "Read,Grep,Glob", "--allowedTools", "Read,Grep,Glob"]
    if agente == "codex":
        return [programa, "exec", *modelo, "--sandbox", "read-only", "--ephemeral", "--skip-git-repo-check",
                "--output-last-message", str(salida), "-"]
    return [programa, *modelo, "--mode", "plan", "--sandbox", "--print"]


def hay_conexion(conf):
    sitio = {"claude": "api.anthropic.com", "codex": "chatgpt.com"}.get(conf["agente_del_repaso"], "google.com")
    try:
        socket.create_connection((sitio, 443), timeout=10).close()
        return True
    except OSError:
        return False


class Cerrojo:
    """Impide dos repasos a la vez. Uno abandonado (por un apagón) caduca a las dos horas."""

    def __enter__(self):
        DATOS.mkdir(exist_ok=True)
        self.ruta = DATOS / "repaso.cerrojo"
        if self.ruta.exists() and time.time() - self.ruta.stat().st_mtime > 7200:
            self.ruta.unlink()
        try:
            os.close(os.open(self.ruta, os.O_CREAT | os.O_EXCL))
        except FileExistsError:
            sys.exit("Ya hay un repaso en marcha.")

    def __exit__(self, *_):
        self.ruta.unlink(missing_ok=True)


def orden_repaso(a):
    conf, estado, ahora = configuracion(), leer_estado(), datetime.now()
    # El día empieza a la hora de corte: antes de esa hora aún cuenta como el anterior.
    dia = (ahora - timedelta(hours=conf["hora_de_corte"])).strftime("%Y-%m-%d")
    if not a.ya and not a.preparar:
        guardar_estado(ultima_vuelta=time.time())   # así «comprobar» sabe que la tarea programada funciona
        if conf["avisar_de_versiones"] and time.time() - estado.get("version_mirada", 0) > 7 * 86400:
            mirar_version()
        if estado.get("ultimo_dia") == dia:
            return
        if estado.get("intentos", {}).get(dia, 0) >= 3:
            return                               # tres fallos: hasta mañana, para no gastar el uso
    with Cerrojo():
        _repaso(a, conf, estado, ahora, dia)


def _repaso(a, conf, estado, ahora, dia):
    inicio, hoy = time.time(), ahora.strftime("%Y-%m-%d")
    if not a.preparar and not hay_conexion(conf):
        apuntar("Sin conexión: se intentará en la próxima vuelta.")
        return
    desde = inicio - a.dias * 86400 if a.dias else max(estado.get("ultimo_repaso", 0), inicio - 7 * 86400)
    texto, fallos = conversaciones_desde(desde)
    for f in fallos:
        apuntar(f"No se ha podido leer {f}")
    desde_txt = datetime.fromtimestamp(desde).strftime("%Y-%m-%d %H:%M")
    if not texto:
        apuntar(f"Nada que repasar desde {desde_txt}.")
        print(f"No hay conversaciones desde {desde_txt}: nada que repasar.")
        if not a.preparar:
            guardar_estado(ultimo_dia=dia)
        return
    (DATOS / "conversaciones.txt").write_text(texto, encoding="utf-8")
    bandeja = entradas_de_la_bandeja()
    medidas, n_bandeja = texto_medidas(conf, bandeja)
    apuntar_medidas(conf, hoy, n_bandeja)
    (DATOS / "tamanos.txt").write_text(medidas, encoding="utf-8")
    semana = ahora.strftime("%G-%V")
    pasada, es_semanal = que_toca_del_perfil(conf, estado, semana, n_bandeja)
    prompt = (AQUI / "repaso-instrucciones.md").read_text(encoding="utf-8")
    prompt = prompt[prompt.index(PRIMERA_LINEA_REPASO):]
    for clave, valor in {"{CARPETA}": AQUI, "{CONVERSACIONES}": DATOS / "conversaciones.txt", "{DESDE}": desde_txt,
                         "{TAMANOS}": DATOS / "tamanos.txt", "{NOTAS}": carpeta_notas(conf), "{PASADA}": pasada,
                         "{PROYECTOS}": ", ".join(conf["proyectos"]) or "(—)", "{HOY}": hoy}.items():
        prompt = prompt.replace(clave, str(valor))
    PROPUESTAS.mkdir(exist_ok=True)
    propuesta = PROPUESTAS / f"{hoy}.md"
    respuesta = DATOS / "respuesta.md"
    respuesta.unlink(missing_ok=True)
    if a.preparar:
        (DATOS / "prompt.txt").write_text(prompt, encoding="utf-8")
        print(f"Preparado sin lanzarlo.\nPrompt: {DATOS / 'prompt.txt'}\nConversaciones: {DATOS / 'conversaciones.txt'}"
              f" ({len(texto.split())} palabras)")
        return
    orden = orden_del_agente(conf, respuesta)
    if not a.ya:
        guardar_estado(intentos={dia: estado.get("intentos", {}).get(dia, 0) + 1})
    apuntar(f"Empieza el repaso, con las conversaciones desde {desde_txt}.")
    entrada = prompt
    if conf["agente_del_repaso"] == "antigravity":    # no lee el prompt de la entrada
        orden, entrada = orden + [prompt], None
    try:
        p = subprocess.run(orden, input=entrada, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           cwd=AQUI, timeout=conf["minutos_maximos"] * 60,
                           env={**os.environ, "MEMORIA_EXPANDIDA_REPASO": "1"},
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))   # en Windows, sin ventana
        dicho = respuesta.read_text(encoding="utf-8") if respuesta.exists() else p.stdout
        error = p.stderr
    except (subprocess.TimeoutExpired, OSError) as e:
        dicho, error = "", str(e)
    m = re.search(rf"^# [^\n]*{hoy}.*", dicho, re.M | re.S)
    if not m:
        apuntar("El repaso no ha terminado bien. " + recorta(error or dicho or "Sin respuesta."))
        sys.exit(f"El repaso no ha terminado bien: está en {DATOS / 'repaso.log'}")
    if propuesta.exists():                       # segundo repaso del mismo día
        propuesta = PROPUESTAS / f"{hoy}-{ahora:%H%M}.md"
    propuesta.write_text(m.group(0).rstrip().removesuffix("```").rstrip() + "\n", encoding="utf-8")
    cambios = {"ultimo_dia": dia, "ultimo_repaso": inicio}
    if es_semanal:
        cambios["ultima_pasada"] = semana
    guardar_estado(**cambios)
    avisar_del_repaso(propuesta)
    apuntar(f"Repaso terminado: {propuesta}")
    print(f"Repaso terminado: {propuesta}")


def avisar_del_repaso(propuesta):
    """Deja la tarea de aplicar la propuesta al agente de la próxima sesión."""
    PENDIENTES.mkdir(exist_ok=True)
    nota = PENDIENTES / "aplicar-repaso.md"
    lista = re.findall(r"^- (.+\.md)$", nota.read_text(encoding="utf-8"), re.M) if nota.exists() else []
    lista = [r for r in lista if Path(r).exists() and r != str(propuesta)] + [str(propuesta)]
    nota.write_text("""---
tarea: Revisar y aplicar lo que propone el repaso diario de la memoria
para: agente
---

Propuestas sin aplicar, de la más antigua a la más reciente:

""" + "\n".join(f"- {r}" for r in lista) + f"""

Cómo se aplican está en {AQUI / 'instrucciones-generales.md'}, en el apartado
sobre aplicar el repaso. Al terminar, borra este archivo.
""", encoding="utf-8")


# ------------------------------------------------------------ crear y conectar
INICIO, FIN = "<!-- memoria-expandida: inicio -->", "<!-- memoria-expandida: fin -->"
AGENTES = {"Claude Code": (CLAUDE, "CLAUDE.md"), "Codex": (CODEX, "AGENTS.md"), "Antigravity": (GEMINI, "GEMINI.md")}


def orden_crear(a):
    origen, destino = AQUI / "plantillas", Path(a.carpeta).expanduser().resolve()
    if not origen.is_dir():
        sys.exit(f"Falta la carpeta de plantillas junto a este programa: {origen}")
    for r in sorted(origen.rglob("*")):
        if r.is_dir():
            continue
        d = destino / r.relative_to(origen)
        if d.exists():
            print(f"ya estaba   {d}")
            continue
        d.parent.mkdir(parents=True, exist_ok=True)
        texto = r.read_text(encoding="utf-8").replace("{MEMORIA}", destino.as_posix())
        d.write_text(texto.replace("{PYTHON}", Path(sys.executable).as_posix()), encoding="utf-8")
        print(f"creado      {d}")
    for nombre in ("pendientes", "propuestas", "datos", "perfil/anexos"):
        (destino / nombre).mkdir(parents=True, exist_ok=True)
    shutil.copy2(Path(__file__).resolve(), destino / "memoria.py")
    conf = destino / "configuracion.json"
    if not conf.exists():
        datos = dict(CONFIG_DE_SERIE)
        for agente, programa in (("claude", "claude"), ("codex", "codex"), ("antigravity", "agy")):
            if shutil.which(programa):
                datos.update(agente_del_repaso=agente, programa_del_agente=shutil.which(programa))
                break
        conf.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nLa memoria está en {destino}")


def bloque_para(agente):
    base = AQUI.as_posix()
    if agente == "Claude Code":                  # incluye los archivos que se citan con @
        base = base.replace(" ", "\\ ")
        lineas = [f"@{base}/instrucciones-generales.md", "", f"@{base}/perfil/nucleo.md", "", f"@{base}/perfil/entradas.md"]
    else:
        lineas = ["Antes de la primera tarea de cada sesión, lee enteros estos tres archivos y síguelos:", "",
                  f"- {base}/instrucciones-generales.md", f"- {base}/perfil/nucleo.md", f"- {base}/perfil/entradas.md"]
    return "\n".join([INICIO, "## Memoria", "", *lineas, FIN])


def sin_bloque(texto):
    return re.sub(r"\n*" + re.escape(INICIO) + r".*?" + re.escape(FIN) + r"\n*", "\n", texto, flags=re.S).lstrip("\n")


def ajustar_claude(quitar):
    """Los ajustes de Claude Code: conservar las conversaciones, notas comunes y aviso de pendientes."""
    ruta = CLAUDE / "settings.json"
    antes = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
    try:
        ajustes = json.loads(antes or "{}")
    except ValueError:
        print(f"Claude Code: no se entiende {ruta}; hay que hacer sus ajustes a mano")
        return
    notas = carpeta_notas(configuracion()).as_posix()
    # Con «args», Claude Code lanza el programa sin pasar por la consola: no hay comillas que valgan.
    nuestro = {"type": "command", "command": Path(sys.executable).as_posix(),
               "args": [(AQUI / "memoria.py").as_posix(), "pendientes"], "timeout": 15}
    ganchos = ajustes.get("hooks", {}).get("SessionStart", [])
    # Se quita el nuestro, si está, sin tocar los demás.
    ganchos = [{**g, "hooks": [h for h in g.get("hooks", []) if h.get("args") != nuestro["args"]]} for g in ganchos]
    ganchos = [g for g in ganchos if g["hooks"]]
    if quitar:
        if ajustes.get("autoMemoryDirectory") == notas:
            del ajustes["autoMemoryDirectory"]
    else:
        ganchos.append({"hooks": [nuestro]})
        if ajustes.get("cleanupPeriodDays", 30) < 365:
            ajustes["cleanupPeriodDays"] = 3650
        if ajustes.setdefault("autoMemoryDirectory", notas) != notas:
            print(f"Claude Code: ya tenía las notas en {ajustes['autoMemoryDirectory']}; no se cambia")
    if ganchos:
        ajustes.setdefault("hooks", {})["SessionStart"] = ganchos
    elif "SessionStart" in ajustes.get("hooks", {}):
        del ajustes["hooks"]["SessionStart"]
        if not ajustes["hooks"]:
            del ajustes["hooks"]
    if antes and json.loads(antes) == ajustes:
        return
    if antes:
        copia = ruta.with_name(f"settings.json.antes-{datetime.now():%Y%m%d-%H%M%S}")
        copia.write_text(antes, encoding="utf-8")
        print(f"Claude Code: copia de los ajustes anteriores en {copia}")
    ruta.resolve().write_text(json.dumps(ajustes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Claude Code: ajustes {'deshechos' if quitar else 'hechos'} en {ruta}")


def orden_conectar(a):
    configuracion()
    quitar = a.orden == "desconectar"
    if CLAUDE.is_dir():
        ajustar_claude(quitar)
    for agente, (carpeta, nombre) in AGENTES.items():
        ruta = carpeta / nombre
        if not carpeta.is_dir():
            print(f"{agente}: no está en este ordenador")
            continue
        antes = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
        despues = sin_bloque(antes) if INICIO in antes else antes
        if not quitar:
            despues = (despues.rstrip() + "\n\n" if despues.strip() else "") + bloque_para(agente) + "\n"
        if antes == despues:
            print(f"{agente}: sin cambios")
            continue
        if antes:
            copia = ruta.with_name(f"{nombre}.antes-{datetime.now():%Y%m%d-%H%M%S}")
            copia.write_text(antes, encoding="utf-8")
            print(f"{agente}: copia de lo anterior en {copia}")
        ruta.resolve().write_text(despues, encoding="utf-8")   # si es un enlace, se conserva
        print(f"{agente}: {'desconectado de' if quitar else 'conectado a'} la memoria en {ruta}")


# --------------------------------------------------------------------- comprobar
def orden_comprobar(a):
    conf, mal = configuracion(), 0

    def linea(bien, texto, remedio=""):
        nonlocal mal
        mal += not bien
        print(("BIEN   " if bien else "FALTA  ") + texto + (f" → {remedio}" if not bien and remedio else ""))

    for nombre in ("perfil/nucleo.md", "perfil/entradas.md", "perfil/archivo.md", "instrucciones-generales.md",
                   "repaso-instrucciones.md"):
        linea((AQUI / nombre).exists(), f"existe {nombre}", "memoria.py crear, desde el paquete descargado")
    linea((carpeta_notas(conf) / "MEMORY.md").exists(), f"índice de las notas en {carpeta_notas(conf)}",
          "revisar «notas» en configuracion.json")
    nucleo = PERFIL / "nucleo.md"
    if nucleo.exists():
        linea(POR_RELLENAR not in nucleo.read_text(encoding="utf-8"), "el núcleo del perfil está rellenado",
              f"quedan apartados con «{POR_RELLENAR}»")
    for ruta, n, tope, objetivo in medir(conf):
        linea(n <= tope, f"{ruta.name}: {n} palabras de {tope}", f"recortarlo hasta {objetivo}")

    for agente, (carpeta, nombre) in AGENTES.items():
        if carpeta.is_dir():
            ruta = carpeta / nombre
            linea(ruta.exists() and bloque_para(agente) in ruta.read_text(encoding="utf-8"),
                  f"{agente} lee la memoria", "memoria.py conectar")
    if CLAUDE.is_dir():
        try:
            ajustes = json.loads((CLAUDE / "settings.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            ajustes = {}
        dias = ajustes.get("cleanupPeriodDays", 30)
        linea(dias >= 365, f"Claude Code guarda las conversaciones {dias} días",
              "memoria.py conectar")
        propia = ajustes.get("autoMemoryDirectory", "")
        linea(bool(propia) and Path(propia).expanduser().resolve() == carpeta_notas(conf),
              "Claude Code usa las notas comunes", f"autoMemoryDirectory en settings.json: {carpeta_notas(conf).as_posix()}")
        linea("memoria.py" in json.dumps(ajustes.get("hooks", {}).get("SessionStart", "")),
              "Claude Code avisa de los pendientes al empezar", "memoria.py conectar")

    con = abrir_indice()
    fallos = poner_al_dia(con)
    cuenta = con.execute("select agente, count(distinct sesion), count(*) from turnos group by agente").fetchall()
    linea(bool(cuenta), "el buscador encuentra conversaciones", "ninguna legible en este ordenador")
    for agente, sesiones, turnos in cuenta:
        print(f"         {agente}: {sesiones} conversaciones, {turnos} mensajes de la persona")
    if fallos:
        print(f"AVISO  {len(fallos)} conversaciones no se han podido leer; la primera, {fallos[0]}")

    nombre = {"claude": "claude", "codex": "codex", "antigravity": "agy"}.get(conf["agente_del_repaso"], "")
    linea(bool(nombre and shutil.which(conf["programa_del_agente"] or nombre)),
          f"agente del repaso: {conf['agente_del_repaso'] or 'sin elegir'}", "revisar configuracion.json")
    ultimo = leer_estado().get("ultimo_repaso")
    linea(bool(ultimo) and time.time() - ultimo < 8 * 86400,
          "último repaso: " + (datetime.fromtimestamp(ultimo).strftime("%Y-%m-%d %H:%M") if ultimo else "ninguno"),
          "memoria.py repaso --ya")
    vuelta = leer_estado().get("ultima_vuelta")
    linea(bool(vuelta) and time.time() - vuelta < 86400, "la tarea programada se ejecuta: "
          + (f"última vez, {datetime.fromtimestamp(vuelta):%Y-%m-%d %H:%M}" if vuelta else "todavía no lo ha hecho"),
          "revisar la tarea programada; si se acaba de crear, esperar diez minutos")
    print("\nTodo en orden." if not mal else f"\nFaltan {mal} cosas.")
    sys.exit(1 if mal else 0)


# ------------------------------------------------------------------------- orden
def main():
    if sys.version_info < (3, 9):
        sys.exit("Hace falta Python 3.9 o posterior.")
    for salida in (sys.stdout, sys.stderr):      # en Windows no siempre es UTF-8
        if salida and hasattr(salida, "reconfigure"):
            salida.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="memoria.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"Memoria expandida {VERSION}")
    sub = ap.add_subparsers(dest="orden", required=True, metavar="ORDEN")

    p = sub.add_parser("crear", help="crea la carpeta de la memoria")
    p.add_argument("carpeta")
    p.set_defaults(f=orden_crear)
    for nombre, ayuda in (("conectar", "los agentes pasan a leer la memoria"), ("desconectar", "dejan de leerla")):
        sub.add_parser(nombre, help=ayuda).set_defaults(f=orden_conectar)
    p = sub.add_parser("buscar", help="busca en las conversaciones",
                       description="Busca en las conversaciones. No distingue tildes ni mayúsculas, y cada palabra vale"
                                   " como comienzo: «margen» encuentra «márgenes». Una frase exacta, entre comillas"
                                   " dobles dentro de las simples: '\"repaso diario\"'.")
    p.add_argument("palabras", nargs="*")
    p.add_argument("--desde", metavar="AAAA-MM-DD")
    p.add_argument("--hasta", metavar="AAAA-MM-DD", help="incluido")
    p.add_argument("--agente", choices=["claude", "codex", "antigravity"])
    p.add_argument("--proyecto", help="parte del nombre de la carpeta de trabajo")
    p.add_argument("--solo-persona", action="store_true", help="solo en lo que escribió la persona")
    p.add_argument("--o", action="store_true", help="basta con una de las palabras")
    p.add_argument("--orden", choices=["relevancia", "fecha"], default="relevancia", dest="orden_resultados")
    p.add_argument("-n", type=int, default=10, help="cuántos resultados (10)")
    p.add_argument("--sesion", help="muestra una sesión entera (basta el comienzo del identificador)")
    p.set_defaults(f=orden_buscar)
    sub.add_parser("pendientes", help="tareas pendientes que toca recordar").set_defaults(f=orden_pendientes)
    p = sub.add_parser("repaso", help="el repaso diario, si hoy toca")
    p.add_argument("--ya", action="store_true", help="ahora, aunque hoy ya se haya hecho")
    p.add_argument("--dias", type=int, help="con las conversaciones de estos días, en vez de las nuevas")
    p.add_argument("--preparar", action="store_true", help="lo prepara todo sin lanzar al agente, para probar")
    p.set_defaults(f=orden_repaso)
    p = sub.add_parser("version", help="si hay una versión más nueva en la web")
    p.add_argument("--no-avisar", action="store_true", help="no volver a avisar de la última versión publicada")
    p.set_defaults(f=orden_version)
    sub.add_parser("comprobar", help="revisa que todo funciona").set_defaults(f=orden_comprobar)

    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
