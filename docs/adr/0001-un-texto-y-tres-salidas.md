# 1. Cada texto se escribe una vez y sale para personas y para la IA

Fecha: 2026-12-07 · Estado: aceptada

## Contexto

El sistema se explicaba en un artículo de blog que el agente leía con su
herramienta de lectura web antes de montarlo. En Claude Code, esa herramienta
puede estar en manos de un agente auxiliar que devuelve un informe, de modo que el
agente que monta el sistema no recibe el texto completo. Además, la página llegaba
con los menús y la columna lateral del blog, y cada agente tenía que programar por
su cuenta el buscador y el repaso.

## Decisión

Los textos están en `contenido/` y los archivos que se instalan, en `piezas/`.
`construir.py` genera de ahí tres salidas: páginas HTML, los mismos textos en
Markdown con un índice (`llms.txt`) y un paquete `.zip` con todo. El prompt pide
descargar el paquete y leer sus archivos en el disco, donde nadie los resume.

La web se genera en GitHub Actions y no se versiona.

## Alternativas descartadas

- **Mejorar el artículo del blog.** No resuelve la lectura incompleta ni permite
  ofrecer los programas.
- **Un prompt con todas las instrucciones dentro.** Demasiado largo para copiarlo y
  no se puede poner al día.
- **Un plugin o una skill de un agente concreto.** Cada agente tiene los suyos, y la
  memoria es para todos.

## Consecuencias

El blog conserva el artículo con un aviso que lleva a la web, y solo se pone al día
la web.

## Evidencia y validación

Comprobado el 2026-12-07 con Claude Code 2.1.337: al pedirle que leyera el artículo,
delegó en un agente `web-fetch` y recibió su informe, no el texto. No se ha
comprobado en Codex ni en Antigravity.
