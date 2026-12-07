# 3. El agente del repaso solo lee, y el programa guarda su respuesta

Fecha: 2026-12-07 · Estado: aceptada

## Contexto

El repaso lanza cada día un agente sin nadie delante, que lee las conversaciones.
En ellas puede haber texto ajeno con instrucciones escondidas. En el sistema
original, el agente tenía permiso para escribir en la carpeta de propuestas, con una
regla de rutas que cada agente expresa de una forma.

## Decisión

El agente solo puede leer. Su respuesta final es la propuesta, y la guarda
`memoria.py`. La aplica el agente de la sesión siguiente, después de comprobarla.

- Claude Code: `--tools Read,Grep,Glob`, sin servidores MCP.
- Codex: `--sandbox read-only`.
- Antigravity: `--mode plan --sandbox`.

## Alternativas descartadas

- **Permiso de escritura en una carpeta.** Depende de reglas de rutas distintas en
  cada agente y en cada sistema.
- **Que el repaso aplique los cambios.** Se equivoca, y nadie lo comprobaría.

## Consecuencias

En Antigravity, el modo de planificación no es una garantía: se abstiene de
escribir, pero no consta que lo tenga impedido. Por eso el montaje prefiere Claude
Code o Codex.

## Evidencia y validación

El 2026-12-07 se hizo un repaso real con cada uno (Claude Code 2.1.337, Codex
0.173.0 y Antigravity 1.5.25): los tres entregaron la propuesta, en 2 min 53 s,
3 min 45 s y 4 min 46 s, y no cambiaron ningún archivo de la memoria. A Antigravity
se le pidió además crear un archivo con esas opciones, y no lo hizo.
