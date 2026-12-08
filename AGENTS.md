# Memoria expandida: instrucciones para agentes

Web y programa que permiten a cualquier persona montar en su ordenador una
memoria compartida por sus agentes de IA. `CLAUDE.md` y `GEMINI.md` son enlaces a
este archivo.

**Este repositorio es público y sirve a cualquiera.** No entra nada del sistema
particular de nadie: ni rutas, ni nombres, ni citas, ni contenido de perfiles.

## Antes de dar un cambio por terminado

1. `python3 construir.py` (falla si hay enlaces internos rotos).
2. `python3 -m unittest discover pruebas`. En GitHub se pasan en Linux, Windows y
   Mac.
3. Si cambia la web, mirarla en pantalla: escritorio y móvil, claro y oscuro,
   también en Firefox.

## Reglas

- **Cada texto se escribe una vez** (ADR 1). La web, el Markdown y el paquete
  salen de `contenido/` y `piezas/`; `_site/` no se edita ni se versiona.
- **Cinco idiomas** (ADR 4). El original es el castellano (`contenido/`,
  `piezas/plantillas/` y `textos/es.json`); las traducciones, en `idiomas/` y
  `textos/`. Un cambio en el original se traduce en el mismo trabajo.
  `pruebas/test_traducciones.py` avisa si a una le falta algo. Órdenes, nombres de
  archivo y marcas del programa no se traducen. La imagen para redes se rehace con
  `node docs/fuentes-imagen/generar.mjs`.
- **Dos lectores distintos.** Las páginas son para personas sin conocimientos
  técnicos: impersonal, frases completas y sin jerga. `montaje-ia.md`,
  `actualizar-ia.md` y las plantillas son para la IA: imperativo y preciso.
- **`memoria.py` es un solo archivo** (ADR 2), sin dependencias, desde Python 3.9,
  para Linux, Windows y Mac, y el agente tiene que poder leerlo entero antes de
  ejecutarlo. Solo se conecta para leer en la web el número de la última versión (ADR
  5), no envía nada, no borra nada de la persona y hace copia antes
  de cambiar un archivo suyo.
- **El agente del repaso solo lee** (ADR 3). No se le da permiso de escritura.
- **Quien ya tiene la memoria no puede quedarse atrás.** Un cambio en el programa
  o en las plantillas que le afecte sube `VERSION` en `memoria.py` y se explica en
  `contenido/novedades.md`, diciendo si conviene actualizar y si hay que hacer algo,
  con la fecha en el título, de donde la toma la web. Después, etiqueta de versión.
  Al publicarla, en el plazo de una semana se avisa a todas las memorias instaladas:
  no se sube por un cambio que solo afecte a la web.
- **Lo que espera a la próxima versión está en la rama `proxima-version`**, porque todo
  lo que entra en `main` se publica al momento. Al sacar una versión se fusiona, se
  cuenta en las novedades y se borra la rama y esta línea. Ahora hay un cambio: la
  versión nueva se mira cada día.
- Los formatos de las conversaciones no están documentados y pueden cambiar con
  cualquier versión de los agentes: si el buscador deja de encontrar algo, se mira
  primero ahí.
- El porqué de cada decisión, en `docs/adr/`.
