---
titulo: El repaso diario
resumen: Una vez al día, un agente relee las conversaciones y propone correcciones en la memoria.
---
Durante el día, los agentes apuntan con prisa, en medio del trabajo, y algunas notas salen mal o se quedan viejas. **Una vez al día, otro agente relee las conversaciones nuevas** y las compara con el perfil, las notas y la wiki. El proceso se inspira en la consolidación de los recuerdos durante el sueño.

## El recorrido del repaso

1. **Al encender el ordenador**, un programa comprueba si el repaso de ese día está hecho. Si no lo está y hay conversaciones nuevas, lanza un agente sin pantalla.
2. **El agente del repaso lee y propone.** Busca criterios que nadie apuntó, notas que ya no son ciertas, duplicados e información que debería cambiar de capa. Solo tiene permiso para leer: el programa guarda su propuesta en un archivo, con el texto actual y el propuesto en cada punto.
3. **El agente de la sesión siguiente comprueba cada punto** y aplica los que resultan ciertos. El repaso también se equivoca: en el primero que se hizo, uno de sus once hallazgos era falso.
4. **Después se lo cuenta a la persona** en pocas líneas. El texto de antes queda guardado para poder deshacer cualquier cambio.

La persona no tiene que aprobar nada por adelantado, con una excepción: antes de retirar un criterio porque parece que ya no lo sigue, se le pregunta. Además, sus citas no se retocan.

## La pasada semanal

Una vez por semana, el repaso revisa además el perfil entero:

- **Coloca cada entrada de la bandeja** en su sitio. Si el criterio ya estaba, no se añade; si contradice otro, lo corrige; si es nuevo, va al núcleo o a un anexo.
- **Busca criterios repetidos**, contradicciones y puntos mal situados.
- **Mide cada documento**, que tiene un tope y un objetivo más bajo. Al superar el tope se recorta hasta el objetivo, para dejar margen y no tener que recortar cada día.

| Documento | Tope | Objetivo |
|---|---|---|
| Núcleo del perfil | 6.500 palabras | 5.500 palabras |
| Cada anexo | 2.000 palabras | 1.600 palabras |
| Índice de las notas | 1.000 palabras | 800 palabras |

Si la bandeja pasa de 800 palabras antes de que toque la pasada, el repaso coloca sus entradas ese mismo día.

## El resultado esperado

En las pruebas que publicó Anthropic, una wiki construida con un proceso de este tipo hizo que el agente pasara de responder bien [el 13 % de las preguntas al 48 %](https://www.anthropic.com/research/components-of-agent-memory) sobre un conjunto de documentos.
