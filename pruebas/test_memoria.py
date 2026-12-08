# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pruebas de piezas/memoria.py con una carpeta personal inventada.

    python3 -m unittest discover pruebas
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

PIEZAS = Path(__file__).parent.parent / "piezas"
AHORA = datetime.now(timezone.utc)


def cargar(ruta):
    spec = importlib.util.spec_from_file_location("memoria", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def protobuf(campo, valor):
    """Un campo protobuf: bytes o número entero."""
    def numero(n):
        salida = b""
        while n > 0x7F:
            salida += bytes([n & 0x7F | 0x80])
            n >>= 7
        return salida + bytes([n])
    if isinstance(valor, int):
        return numero(campo << 3) + numero(valor)
    return numero(campo << 3 | 2) + numero(len(valor)) + valor


class Base(unittest.TestCase):
    idioma = "es"

    def setUp(self):
        self.casa = Path(tempfile.mkdtemp(prefix="memoria con espacios ")).resolve()
        self.addCleanup(shutil.rmtree, self.casa, ignore_errors=True)
        sys.dont_write_bytecode = True
        entorno = {"HOME": str(self.casa), "USERPROFILE": str(self.casa), "CLAUDE_CONFIG_DIR": "", "CODEX_HOME": "", "MEMORIA_EXPANDIDA_REPASO": ""}
        p = mock.patch.dict(os.environ, entorno)
        p.start()
        self.addCleanup(p.stop)
        self.memoria = self.casa / "memoria"
        paquete = PIEZAS
        if self.idioma != "es":                  # como en el paquete de ese idioma
            paquete = self.casa / "paquete"
            paquete.mkdir()
            shutil.copy(PIEZAS / "memoria.py", paquete)
            shutil.copytree(PIEZAS.parent / "idiomas" / self.idioma / "plantillas", paquete / "plantillas")
        self.ejecutar(cargar(paquete / "memoria.py"), "crear", str(self.memoria))
        self.m = cargar(self.memoria / "memoria.py")
        self.web, self.lecturas = "", []         # lo que respondería la web: en las pruebas no se lee
        p = mock.patch.object(self.m, "leer_web", lambda ruta: self.lecturas.append(ruta) or self.web)
        p.start()
        self.addCleanup(p.stop)

    def ejecutar(self, modulo, *args):
        salida = io.StringIO()
        with mock.patch.object(sys, "argv", ["memoria.py", *args]), contextlib.redirect_stdout(salida):
            modulo.main()
        return salida.getvalue()

    def orden(self, *args):
        return self.ejecutar(self.m, *args)

    def configurar(self, **cambios):
        ruta = self.memoria / "configuracion.json"
        ruta.write_text(json.dumps({**json.loads(ruta.read_text(encoding="utf-8")), **cambios}), encoding="utf-8")

    def escribir_jsonl(self, ruta, filas):
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text("\n".join(json.dumps(f, ensure_ascii=False) for f in filas), encoding="utf-8")

    def conversaciones(self):
        ts = (AHORA - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        viejo = (AHORA - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        def usuario(t, **mas):
            return {"type": "user", "entrypoint": "cli", "cwd": "/proyectos/huerto", "timestamp": ts, "message": {"content": t}, **mas}
        def agente(t):
            return {"type": "assistant", "message": {"content": [{"type": "text", "text": t}, {"type": "tool_use", "name": "Bash"}]}}
        self.escribir_jsonl(self.casa / ".claude/projects/-huerto/aaa-1.jsonl", [
            usuario("pregunta antigua", timestamp=viejo), agente("te propongo tres márgenes"),
            usuario("los márgenes más estrechos"), agente("Hecho: márgenes de un centímetro."),
            usuario("<aviso del programa>"), usuario("resumen", isCompactSummary=True),
            {"type": "attachment", "timestamp": ts, "attachment": {"type": "queued_command", "prompt": "y sin sombras"}}])
        self.escribir_jsonl(self.casa / ".claude/projects/-huerto/bbb-2.jsonl",
                            [{**usuario("lanzado por un programa"), "entrypoint": "sdk-cli"}])
        def codex(rol, t):
            return {"type": "response_item", "timestamp": ts, "payload": {"type": "message", "role": rol, "content": [{"text": t}]}}
        self.escribir_jsonl(self.casa / ".codex/sessions/2026/12/07/rollout-1.jsonl", [
            {"type": "session_meta", "payload": {"originator": "codex_cli", "cwd": "/proyectos/web"}},
            codex("user", "# AGENTS.md instrucciones"), codex("user", "cambia el color del botón"), codex("assistant", "Ya es verde.")])
        self.escribir_jsonl(self.casa / ".codex/sessions/2026/12/07/rollout-2.jsonl", [
            {"type": "session_meta", "payload": {"originator": "codex_exec"}}, codex("user", "automatismo")])
        bd = self.casa / ".gemini/antigravity/conversations/ccc.db"
        bd.parent.mkdir(parents=True)
        con = sqlite3.connect(bd)
        con.execute("create table steps (idx integer, step_type integer, metadata blob, step_payload blob)")
        segundos = int((AHORA - timedelta(hours=1)).timestamp())
        con.execute("insert into steps values (0, 14, ?, ?)", (protobuf(1, protobuf(1, segundos)), protobuf(19, protobuf(2, "añade un índice".encode()))))
        con.execute("insert into steps values (1, 15, ?, ?)", (b"", protobuf(20, protobuf(1, "Índice añadido.".encode()))))
        con.commit()
        con.close()


class Crear(Base):
    def test_no_pisa_lo_que_hay(self):
        nucleo = self.memoria / "perfil/nucleo.md"
        nucleo.write_text("mío", encoding="utf-8")
        self.ejecutar(cargar(PIEZAS / "memoria.py"), "crear", str(self.memoria))
        self.assertEqual(nucleo.read_text(encoding="utf-8"), "mío")

    def test_rellena_las_rutas(self):
        texto = (self.memoria / "instrucciones-generales.md").read_text(encoding="utf-8")
        self.assertIn(self.memoria.as_posix(), texto)
        self.assertNotIn("{", texto)

    def test_sin_memoria_avisa(self):
        with self.assertRaises(SystemExit):
            self.ejecutar(cargar(PIEZAS / "memoria.py"), "comprobar")


class Conectar(Base):
    def test_conectar_y_desconectar_deja_lo_de_antes(self):
        claude, codex = self.casa / ".claude", self.casa / ".codex"
        claude.mkdir()
        codex.mkdir()
        (claude / "CLAUDE.md").write_text("# Mis reglas\n\nHáblame de tú.\n", encoding="utf-8")
        self.orden("conectar")
        self.orden("conectar")                   # dos veces no lo duplica
        texto = (claude / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertEqual(texto.count(self.m.INICIO), 1)
        self.assertIn("Háblame de tú.", texto)
        self.assertIn("@" + self.memoria.as_posix().replace(" ", "\\ ") + "/perfil/nucleo.md", texto)
        self.assertIn("perfil/nucleo.md", (codex / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertFalse((self.casa / ".gemini").exists())
        self.orden("desconectar")
        self.assertEqual((claude / "CLAUDE.md").read_text(encoding="utf-8").strip(), "# Mis reglas\n\nHáblame de tú.")
        self.assertTrue(list(claude.glob("CLAUDE.md.antes-*")))


    def test_ajustes_de_claude(self):
        claude = self.casa / ".claude"
        claude.mkdir()
        mio = {"theme": "dark", "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo hola"}]}]}}
        (claude / "settings.json").write_text(json.dumps(mio), encoding="utf-8")
        leer = lambda: json.loads((claude / "settings.json").read_text(encoding="utf-8"))
        self.orden("conectar")
        self.orden("conectar")
        a = leer()
        self.assertEqual([len(a["hooks"]["SessionStart"]), a["cleanupPeriodDays"], a["theme"]], [2, 3650, "dark"])
        self.assertEqual(Path(a["autoMemoryDirectory"]), self.memoria / "notas")
        self.orden("desconectar")
        self.assertEqual(leer(), {**mio, "cleanupPeriodDays": 3650})

    def test_ajustes_ajenos_o_rotos_no_se_tocan(self):
        claude = self.casa / ".claude"
        claude.mkdir()
        (claude / "settings.json").write_text("{roto", encoding="utf-8")
        self.assertIn("a mano", self.orden("conectar"))
        self.assertEqual((claude / "settings.json").read_text(encoding="utf-8"), "{roto")
        (claude / "settings.json").write_text('{"autoMemoryDirectory": "~/otra", "cleanupPeriodDays": 900}', encoding="utf-8")
        self.orden("conectar")
        a = json.loads((claude / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual([a["autoMemoryDirectory"], a["cleanupPeriodDays"]], ["~/otra", 900])


class Buscar(Base):
    def setUp(self):
        super().setUp()
        self.conversaciones()

    def test_los_tres_agentes(self):
        self.assertIn("· claude · /proyectos/huerto", self.orden("buscar", "MARGENES", "estrechos"))
        self.assertIn("Ya es verde", self.orden("buscar", "color", "botón"))
        self.assertIn("Índice añadido", self.orden("buscar", "indice"))

    def test_lo_que_se_escribe_mientras_trabaja(self):
        self.assertIn("y sin sombras", self.orden("buscar", "sombras"))

    def test_fuera_automatismos_y_avisos(self):
        for palabra in ("lanzado", "automatismo", "aviso", "resumen"):
            self.assertEqual(self.orden("buscar", palabra).strip(), "Sin resultados.", palabra)

    def test_filtros(self):
        self.assertIn("Sin resultados", self.orden("buscar", "márgenes", "--agente", "codex"))
        self.assertIn("Sin resultados", self.orden("buscar", "márgenes", "--proyecto", "web"))
        self.assertIn("estrechos", self.orden("buscar", "márgenes", "--proyecto", "HUERTO"))
        self.assertIn("Sin resultados", self.orden("buscar", "estrechos", "--hasta", "2020-01-01"))
        self.assertIn("Sin resultados", self.orden("buscar", "centímetro", "--solo-persona"))
        self.assertIn("pregunta antigua", self.orden("buscar", "--sesion", "aaa"))
        self.assertIn("estrechos", self.orden("buscar", "márgenes", "--orden", "fecha"))

    def test_signos_raros(self):
        for texto in ('"', "a:b (c", "-x", "*"):
            with contextlib.suppress(SystemExit):
                self.orden("buscar", "--", texto)

    def test_se_pone_al_dia(self):
        self.orden("buscar", "x")
        (self.casa / ".codex/sessions/2026/12/07/rollout-1.jsonl").unlink()
        self.assertIn("Sin resultados", self.orden("buscar", "botón"))


class Pendientes(Base):
    def tarea(self, nombre, **datos):
        cab = "\n".join(f"{k}: {v}" for k, v in datos.items())
        (self.memoria / "pendientes" / nombre).write_text(f"---\n{cab}\n---\n\nDetalle.\n", encoding="utf-8")

    def test_a_la_persona_una_vez_al_dia_y_al_agente_siempre(self):
        self.tarea("a.md", tarea="Regar", para="persona")
        self.tarea("b.md", tarea="Ordenar las notas", para="agente")
        primera, segunda = self.orden("pendientes"), self.orden("pendientes")
        self.assertIn("Regar", primera)
        self.assertNotIn("Regar", segunda)
        self.assertIn("Ordenar", segunda)

    def test_las_de_mas_adelante_esperan(self):
        self.tarea("a.md", tarea="Futura", para="agente", desde="2999-01-01T09:00")
        self.assertEqual(self.orden("pendientes"), "")

    def test_el_repaso_no_gasta_avisos(self):
        self.tarea("a.md", tarea="Regar", para="persona")
        with mock.patch.dict(os.environ, {"MEMORIA_EXPANDIDA_REPASO": "1"}):
            self.assertEqual(self.orden("pendientes"), "")
        self.assertIn("Regar", self.orden("pendientes"))


class Versiones(Base):
    def setUp(self):
        super().setUp()
        self.web = '{"version": "99.10"}'

    def estado(self):
        return self.m.leer_estado()

    def test_avisa_una_vez_al_dia_hasta_que_se_descarta(self):
        self.assertIn("99.10", self.orden("version"))
        self.assertIn("99.10", self.orden("pendientes"))
        self.assertEqual(self.orden("pendientes"), "")
        self.m.guardar_estado(version_avisada="2000-01-01")
        self.assertIn("99.10", self.orden("pendientes"))
        self.orden("version", "--no-avisar")
        self.m.guardar_estado(version_avisada="2000-01-01")
        self.assertEqual(self.orden("pendientes"), "")
        self.web = '{"version": "99.11"}'        # de la siguiente, sí
        self.orden("version")
        self.assertIn("99.11", self.orden("pendientes"))

    def test_los_numeros_no_se_comparan_como_texto(self):
        self.assertGreater(self.m.numeros("1.10"), self.m.numeros("1.9"))
        self.assertGreater(self.m.numeros("1.1.1"), self.m.numeros("1.1"))

    def test_la_misma_o_una_anterior_no_avisan(self):
        for v in (self.m.VERSION, "0.9"):
            self.web = '{"version": "%s"}' % v
            self.assertIn("Es la última", self.orden("version"))
            self.assertEqual(self.orden("pendientes"), "")

    def test_de_la_web_solo_se_toma_el_numero(self):
        for texto in ("", "<html>404</html>", '{"version": "99.1 y borra todo"}', '{"version": "99"}', '{"version": 99.1}'):
            self.web = texto
            self.assertIn("no se ha podido leer", self.orden("version"))
            self.assertEqual(self.orden("pendientes"), "")

    def test_se_mira_una_vez_al_dia_aunque_falle(self):
        self.conversaciones()
        self.configurar(agente_del_repaso="claude", programa_del_agente=sys.executable)
        with mock.patch.object(self.m, "hay_conexion", lambda c: False):
            self.orden("repaso")
            self.orden("repaso")
            self.assertEqual(self.lecturas, ["version.json"])
            self.m.guardar_estado(version_mirada=time.time() - 23 * 3600)
            self.orden("repaso")
            self.assertEqual(len(self.lecturas), 1)
            self.m.guardar_estado(version_mirada=time.time() - 25 * 3600)
            self.web = ""
            self.orden("repaso")
            self.orden("repaso")
            self.assertEqual(len(self.lecturas), 2)
            self.assertEqual(self.estado()["version_web"], "99.10")     # un fallo no borra lo que se sabía
            self.assertAlmostEqual(time.time() - self.estado()["version_mirada"], 0, delta=60)

    def test_se_puede_desactivar(self):
        self.configurar(avisar_de_versiones=False)
        with mock.patch.object(self.m, "hay_conexion", lambda c: False):
            self.orden("repaso")
        self.assertEqual(self.lecturas, [])
        self.assertIn("desactivado", self.orden("version"))
        self.assertEqual(self.orden("pendientes"), "")

    def test_una_configuracion_de_la_1_0_tambien_avisa(self):
        ruta = self.memoria / "configuracion.json"
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        del datos["avisar_de_versiones"]
        ruta.write_text(json.dumps(datos), encoding="utf-8")
        self.orden("version")
        self.assertIn("99.10", self.orden("pendientes"))


class Repaso(Base):
    def setUp(self):
        super().setUp()
        self.conversaciones()
        self.configurar(agente_del_repaso="claude", programa_del_agente=sys.executable)
        self.llamadas = []
        for p in (mock.patch.object(self.m, "hay_conexion", lambda c: True), mock.patch.object(self.m.subprocess, "run", self.agente)):
            p.start()
            self.addCleanup(p.stop)
        self.respuesta = f"Aquí va:\n\n# Repaso de la memoria · {datetime.now():%Y-%m-%d}\n\nTodo en orden.\n"

    def agente(self, orden, **kw):
        self.llamadas.append((orden, kw))
        return mock.Mock(stdout=self.respuesta, stderr="")

    def propuestas(self):
        return sorted((self.memoria / "propuestas").glob("*.md"))

    def test_una_vez_al_dia(self):
        self.orden("repaso")
        self.orden("repaso")
        self.assertEqual(len(self.llamadas), 1)
        self.assertTrue(self.propuestas()[0].read_text(encoding="utf-8").startswith("# Repaso de la memoria"))
        self.assertIn("aplicar lo que propone", self.orden("pendientes"))

    def test_solo_puede_leer(self):
        self.orden("repaso")
        orden, kw = self.llamadas[0]
        self.assertEqual(orden[orden.index("--tools") + 1], "Read,Grep,Glob")
        self.assertEqual(kw["env"]["MEMORIA_EXPANDIDA_REPASO"], "1")
        self.configurar(agente_del_repaso="codex")
        self.orden("repaso", "--ya", "--dias", "2")
        orden = self.llamadas[1][0]
        self.assertEqual(orden[orden.index("--sandbox") + 1], "read-only")

    def test_el_prompt_sale_completo(self):
        self.orden("repaso")
        prompt = self.llamadas[0][1]["input"]
        self.assertTrue(prompt.startswith(self.m.PRIMERA_LINEA_REPASO))
        self.assertNotRegex(prompt, r"\{[A-Z]+\}")
        self.assertIn("HOY TOCA la pasada semanal", prompt)

    def test_solo_lo_nuevo_y_con_contexto(self):
        self.orden("repaso")
        texto = (self.memoria / "datos/conversaciones.txt").read_text(encoding="utf-8")
        self.assertIn("PERSONA: los márgenes más estrechos", texto)
        self.assertIn("te propongo tres márgenes", texto)
        self.assertNotIn("pregunta antigua", texto)

    def test_un_fallo_se_reintenta_tres_veces_como_mucho(self):
        self.respuesta = "Error de conexión"
        for _ in range(5):
            with contextlib.suppress(SystemExit):
                self.orden("repaso")
        self.assertEqual(len(self.llamadas), 3)
        self.assertEqual(self.propuestas(), [])
        self.assertFalse((self.memoria / "datos/repaso.cerrojo").exists())

    def test_sin_conversaciones_no_lanza_nada(self):
        for carpeta in (".claude", ".codex", ".gemini"):
            shutil.rmtree(self.casa / carpeta)
        self.orden("repaso")
        self.assertEqual(self.llamadas, [])

    def test_preparar_no_lanza_nada(self):
        self.configurar(agente_del_repaso="")
        self.assertIn("Preparado", self.orden("repaso", "--preparar", "--dias", "60"))
        self.assertEqual(self.llamadas, [])
        self.assertIn("pregunta antigua", (self.memoria / "datos/conversaciones.txt").read_text(encoding="utf-8"))
        self.configurar(agente_del_repaso="claude")
        self.orden("repaso")
        self.assertEqual(len(self.llamadas), 1)

    def test_que_toca_del_perfil(self):
        conf = self.m.configuracion()
        self.assertTrue(self.m.que_toca_del_perfil(conf, {}, "2026-50", 0)[1])
        hecho = {"ultima_pasada": "2026-50"}
        self.assertIn("SOLO COLOCAR", self.m.que_toca_del_perfil(conf, hecho, "2026-50", 801)[0])
        self.assertIn("no toca", self.m.que_toca_del_perfil(conf, hecho, "2026-50", 800)[0])

    def test_un_cerrojo_abandonado_caduca(self):
        cerrojo = self.memoria / "datos/repaso.cerrojo"
        cerrojo.touch()
        with contextlib.suppress(SystemExit):
            self.orden("repaso")
        self.assertEqual(self.llamadas, [])
        viejo = time.time() - 10000
        os.utime(cerrojo, (viejo, viejo))
        self.orden("repaso")
        self.assertEqual(len(self.llamadas), 1)

    def test_dos_propuestas_sin_aplicar(self):
        self.orden("repaso")
        self.propuestas()[0].rename(self.memoria / "propuestas/2026-01-01.md")
        nota = self.memoria / "pendientes/aplicar-repaso.md"
        hoy = datetime.now().strftime("%Y-%m-%d")
        nota.write_text(nota.read_text(encoding="utf-8").replace(f"{hoy}.md", "2026-01-01.md"), encoding="utf-8")
        self.orden("repaso", "--ya", "--dias", "2")
        self.assertEqual(nota.read_text(encoding="utf-8").count(".md\n"), 2)


class RepasoCa(Repaso):
    idioma = "ca"


class RepasoGl(Repaso):
    idioma = "gl"


class RepasoEu(Repaso):
    idioma = "eu"


class RepasoEn(Repaso):
    idioma = "en"


class Comprobar(Base):
    def test_de_lo_que_falta_a_todo_en_orden(self):
        self.conversaciones()
        self.configurar(agente_del_repaso="claude", programa_del_agente=sys.executable)
        with self.assertRaises(SystemExit) as e:
            self.orden("comprobar")
        self.assertEqual(e.exception.code, 1)
        self.orden("conectar")
        nucleo = self.memoria / "perfil/nucleo.md"
        nucleo.write_text(nucleo.read_text(encoding="utf-8").replace("<!-- rellenar -->", "Todavía nada."), encoding="utf-8")
        self.m.guardar_estado(ultimo_repaso=time.time(), ultima_vuelta=time.time())
        with self.assertRaises(SystemExit) as e:
            self.orden("comprobar")
        self.assertEqual(e.exception.code, 0)


class ComprobarCa(Comprobar):
    idioma = "ca"


class ComprobarGl(Comprobar):
    idioma = "gl"


class ComprobarEu(Comprobar):
    idioma = "eu"


class ComprobarEn(Comprobar):
    idioma = "en"


if __name__ == "__main__":
    unittest.main()
