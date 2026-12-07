# 2. Un solo programa, en Python y sin dependencias

Fecha: 2026-12-07 · Estado: aceptada

## Contexto

El sistema original eran varios guiones de Bash y Python pensados para un
ordenador con Linux. Aquí los instala un agente en ordenadores distintos, y la
persona no tiene por qué saber programar.

## Decisión

`piezas/memoria.py` reúne todo: crear la carpeta, conectar los agentes, buscar,
avisar de los pendientes, hacer el repaso y comprobar. Solo usa la biblioteca de
Python (desde la 3.9) y funciona en Linux, Windows y Mac. Todo vive en una carpeta
que se puede copiar o borrar entera.

Las notas son comunes a todos los agentes: Claude Code admite elegir su carpeta con
`autoMemoryDirectory`.

## Alternativas descartadas

- **Varios programas.** Más piezas que copiar, programar y poner al día.
- **Que cada agente los programe.** Era lo que pasaba con el artículo; salían
  incompletos (por ejemplo, sin leer las conversaciones de Antigravity).
- **Un paquete instalable con pip.** Añade un paso que falla con frecuencia y
  esconde el código que el agente debe revisar.

## Consecuencias

Los formatos en que guardan las conversaciones los tres agentes no están
documentados y pueden cambiar. Los lectores se han hecho mirando los datos: un
archivo que no se entiende se salta con un aviso.

En Antigravity, las conversaciones antiguas (`.pb`) están cifradas y no se leen.

## Evidencia y validación

- Pruebas con datos inventados, que en GitHub se pasan en los tres sistemas.
- Con datos reales en Linux (2026-12-07): 1.913 conversaciones de los tres agentes
  indexadas en 99 segundos la primera vez; el índice ocupa 60 MB y las búsquedas
  siguientes tardan 0,2 segundos.
- `autoMemoryDirectory`: documentado en
  https://code.claude.com/docs/en/memory#storage-location y probado con Claude Code
  2.1.337.
- Montaje completo hecho por un agente que solo tenía el paquete, en una carpeta
  personal inventada, en Linux (2026-12-07).
- Pendiente de validar: un montaje completo en Windows y en Mac.
