# 4. La web y el paquete, en cinco idiomas; el programa, en uno

Fecha: 2026-12-07 · Estado: aceptada

## Contexto

La web se publica en castellano, catalán, gallego, euskera e inglés. Además de las
páginas, se muestran y se instalan archivos que la persona puede leer: las
instrucciones para el agente y las plantillas.

## Decisión

- Se traducen las páginas, las instrucciones para el agente y las plantillas, y cada
  idioma tiene su paquete. El castellano va en la raíz del sitio, para que las
  direcciones del prompt no cambien, y los demás, en su carpeta con los mismos
  nombres de página.
- `memoria.py` es uno solo, con los mensajes en castellano, porque los lee el agente.
  Las marcas que el programa busca en las plantillas no dependen del idioma: una línea
  entre corchetes, un comentario HTML y la fecha en el título de la propuesta.
- La portada lleva la primera vez al idioma del navegador y después al último elegido.
  Las demás direcciones llevan siempre al idioma que indican.

## Alternativas descartadas

- **Traducir solo las páginas** y dejar las instrucciones en castellano. Es menos
  trabajo, pero la persona no podría leer en su idioma qué cambia en su ordenador, y
  su perfil empezaría en otra lengua.
- **Traducir los mensajes del programa.** Lo complica sin provecho para la persona.

## Consecuencias

Cada cambio en un texto obliga a cambiar cinco. Los nombres de archivos y carpetas
siguen en castellano en todos los idiomas.

## Evidencia y validación

`pruebas/test_traducciones.py` compara la estructura de cada traducción con el
original, y las pruebas del repaso se ejecutan con las plantillas de cada idioma.
