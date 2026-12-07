# Actualización de Memoria expandida

Instrucciones para el agente de IA que pone al día una memoria ya montada. Todo
lo que sea de la persona (perfil, notas, tareas, propuestas y configuración) se
conserva.

## 1. Saber qué hay

Busca la carpeta de la memoria. La dicen las instrucciones generales del agente
(`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` o `~/.gemini/GEMINI.md`).

- **Si tiene `memoria.py` y `configuracion.json`**, sigue en el punto 2.
- **Si se montó a partir del artículo del blog**, sigue en el punto 3.
- **Si no hay ninguna**, sigue `MONTAJE.md`.

## 2. De una versión a otra

1. Compara `python3 MEMORIA/memoria.py --version` con la de
   `piezas/memoria.py`. Si son iguales, díselo a la persona y termina.
2. Lee en `NOVEDADES.md` las versiones posteriores a la suya: cada una dice qué
   cambia y si hay que hacer algo.
3. Guarda una copia de `MEMORIA` en otra carpeta, sin `datos/`.
4. Sustituye `MEMORIA/memoria.py` por el nuevo. Si la persona o un agente lo
   había cambiado, lleva ese cambio al nuevo si sigue haciendo falta.
5. Compara `instrucciones-generales.md` y `repaso-instrucciones.md` con las de
   `piezas/plantillas`, donde `{MEMORIA}` y `{PYTHON}` son rutas. Incorpora lo
   nuevo sin quitar lo que se haya adaptado a la persona. Las demás plantillas no
   se tocan.
6. Pon la versión nueva en `configuracion.json`, ejecuta `conectar` y después
   `comprobar`, y arregla lo que salga como «FALTA».
7. Cuéntale en tres líneas qué ha cambiado para ella.

## 3. De una memoria montada con el artículo

Cada una es distinta, porque la programó el agente que la montó.

1. Haz inventario: dónde está el perfil, la bandeja, las notas, las tareas
   pendientes, el buscador, el repaso y su tarea programada. Guarda una copia.
2. Dile a la persona qué tiene, qué ganaría con el cambio y si algo suyo funciona
   mejor que lo de aquí. Sigue solo si está de acuerdo.
3. Monta la carpeta nueva con `MONTAJE.md`, saltándote lo que ya esté hecho, y
   lleva a ella el perfil, la bandeja, los anexos, las notas y las tareas, sin
   cambiarles el texto. El perfil, en `perfil/nucleo.md`.
4. Lo que funcione mejor en la suya se conserva, adaptado.
5. Quita la tarea programada y los avisos anteriores, para que el repaso no se
   haga dos veces. Los archivos viejos se dejan donde están hasta que ella diga
   que se borren.
6. Ejecuta `comprobar` y cuéntale el resultado.
