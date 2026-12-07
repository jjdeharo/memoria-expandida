---
titulo: Montar o actualizar la memoria
resumen: Los requisitos, el prompt para montar la memoria por primera vez y el prompt para actualizar la que ya existe.
---
## Requisitos

Solo hace falta **un agente instalado en el ordenador**, en su versión de consola o de escritorio, como Claude Code, Codex o Antigravity. El artículo [«Consolas de IA: qué son y cómo se instalan»](https://educacion.bilateria.org/consolas-de-ia-en-2026-que-son-como-se-instalan-y-que-cuestan-ahora) explica cuáles hay y cómo se instalan. En las versiones web no funciona, porque no pueden leer ni escribir los archivos del ordenador, que es donde está la memoria.

Tampoco hace falta un servidor, ya que el repaso diario se hace al encender el ordenador.

## Montarla por primera vez

El prompt se copia en el agente una sola vez. A partir de ahí, él crea todas las piezas y pregunta únicamente los datos que no puede saber.

<!-- prompt-montar -->

Desde ese momento, cada sesión nueva utiliza la memoria. La persona solo tiene que leer el resumen de los cambios del repaso y pedir que se deshaga alguno si no le convence.

## Actualizar la que ya existe {#ya-existe}

Una memoria que ya funciona se actualiza con otro prompt. **El perfil, las notas y las tareas se conservan.** Sirve también para las memorias que se montaron a partir del artículo [«Agentes de IA con mente colectiva que aprenden mientras duermen»](https://educacion.bilateria.org/agentes-de-ia-que-aprenden-mientras-duermen).

<!-- prompt-actualizar -->

<!-- version -->

Además, desde la versión 1.1, **la propia memoria avisa**. Una vez por semana comprueba en esta web si hay una versión nueva. Si la hay, el agente lo dice al empezar la sesión y pregunta si la instala. Si no se le contesta, lo repite una vez al día. Si la respuesta es que no, no vuelve a avisar hasta la siguiente.

Los cambios de cada versión están en [Novedades](novedades.html), donde se indica si conviene actualizar.

## Pasos que sigue el agente al montarla

El agente recibe estas instrucciones junto con los archivos. No hace falta leerlas para montar la memoria, pero permiten saber con detalle qué cambia en el ordenador.

<!-- montaje-ia -->
