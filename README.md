# Memoria expandida

Memoria compartida para los agentes de inteligencia artificial del ordenador
(Claude Code, Codex y Antigravity).

**Web:** https://jjdeharo.github.io/memoria-expandida/

Todos los agentes comparten conocimientos y experiencia a través de una memoria de
cuatro capas (perfil, notas, wiki de los proyectos y conversaciones), que un repaso
diario mantiene al día. Normalmente, cada sesión empieza sin recordar la anterior. Con
esta memoria, una corrección hecha a un agente sirve también para los demás.

## Montarla por primera vez

Se le da al agente este prompt:

> Monta en este ordenador el sistema Memoria expandida y adáptalo a mí. Descarga
> https://jjdeharo.github.io/memoria-expandida/memoria-expandida.zip,
> descomprímelo en una carpeta nueva, lee entero el archivo MONTAJE.md y sigue sus
> pasos. Revisa el programa antes de ejecutarlo y pregúntame solo los datos que no
> puedas saber.

## Actualizar la que ya existe

> Pon al día la memoria de los agentes de este ordenador con la última versión de
> Memoria expandida. Descarga
> https://jjdeharo.github.io/memoria-expandida/memoria-expandida.zip, descomprímelo
> en una carpeta nueva, lee entero el archivo ACTUALIZAR.md y sigue sus pasos.
> Conserva mi perfil, mis notas y mis tareas.

## Organización del repositorio

| Carpeta o archivo | Contenido |
|---|---|
| `contenido/` | Los textos de la web. `montaje-ia.md` y `actualizar-ia.md` son las instrucciones para la IA (`MONTAJE.md` y `ACTUALIZAR.md` en el paquete) |
| `idiomas/`, `textos/` | Las traducciones al catalán, gallego, euskera e inglés, y los rótulos de la web en cada idioma |
| `piezas/` | El programa (`memoria.py`) y las plantillas que se instalan |
| `recursos/` | Estilos, tipografía e imágenes de la web |
| `construir.py` | Genera en `_site/` la web, los textos en Markdown y el paquete |
| `pruebas/` | Pruebas del programa |
| `docs/adr/` | Registro de decisiones |

```bash
pip install markdown
python3 construir.py
python3 -m unittest discover pruebas
```

## Licencias

Programa: [AGPL v3 o posterior](LICENSE). Textos y plantillas:
[CC BY-SA 4.0](LICENSE-CONTENIDOS). © 2026 [Juan José de Haro](https://bilateria.org).
