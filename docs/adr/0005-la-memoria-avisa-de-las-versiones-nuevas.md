# 5. La memoria avisa de las versiones nuevas

Fecha: 2026-12-07 · Estado: aceptada

## Contexto

La memoria se monta en el ordenador de cada persona y allí se queda. Con la versión
1.0 no había forma de saber si existía otra más nueva sin entrar en la web.

## Decisión

Una vez al día, la tarea programada del repaso lee `version.json` en la web, que
solo contiene el número de la última versión. Si es mayor que la instalada,
`memoria.py pendientes` se lo dice al agente al empezar la sesión, y él pregunta a la
persona si la actualiza. Se repite una vez al día hasta que responde; si dice que no,
se calla hasta la versión siguiente (`memoria.py version --no-avisar`).

- **No se actualiza nada sin permiso.**
- **De la web solo se acepta un número**, comprobado con una expresión regular. El
  aviso lo redacta el programa: un texto que llegara de fuera lo leería el agente como
  una instrucción.
- **No se envía nada de la persona**, y se puede desactivar (`avisar_de_versiones`).
- **Cada día y no cada semana**, como en la 1.1: un arreglo podía tardar siete días en
  anunciarse. Leer un número no cuesta nada, y el aviso solo sale si hay versión nueva.
- Se mira en la tarea programada y no al empezar la sesión, para no retrasarla.

## Alternativas descartadas

- **Actualización automática.** Cambiaría un programa en el ordenador de otra persona
  sin que lo supiera, y cada memoria puede estar adaptada.
- **Que la persona lo mire en la web.** Nadie lo haría.
- **Un comprobador en la web.** Una página no puede saber qué hay instalado en el
  ordenador.

## Consecuencias

`version.json` no puede cambiar de ruta ni de formato: lo leen memorias ya instaladas.
Las de la versión 1.0 no avisan y hay que actualizarlas una vez a mano. Las de la 1.1
lo miran una vez por semana hasta que se actualizan.

## Evidencia y validación

Si Python no puede leer la web (en Mac, la instalación de python.org no trae los
certificados hasta que se ejecuta un paso aparte), se prueba con `curl`, que viene con
Mac y con Windows 10 y posteriores. Pruebas en `pruebas/test_memoria.py`, clase
`Versiones`. Pendiente de validar: el aviso en un Windows y un Mac reales.
