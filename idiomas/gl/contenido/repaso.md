---
titulo: O repaso diario
resumen: Unha vez ao día, un axente volve ler as conversas e propón correccións na memoria.
---
Durante o día, os axentes anotan con présa, no medio do traballo, e algunhas notas saen mal ou quedan vellas. **Unha vez ao día, outro axente volve ler as conversas novas** e compáraas co perfil, as notas e o wiki. O proceso inspírase na consolidación dos recordos durante o sono.

## O percorrido do repaso

1. **Ao acender o ordenador**, un programa comproba se o repaso dese día está feito. Se non está feito e hai conversas novas, inicia un axente sen pantalla.
2. **O axente do repaso le e propón.** Busca criterios que ninguén anotou, notas que xa non son certas, duplicados e información que debería cambiar de capa. Non cambia ningún ficheiro: o programa garda a súa proposta nun ficheiro, co texto actual e o proposto en cada punto.
3. **O axente da sesión seguinte comproba cada punto** e aplica os que resultan certos. O repaso tamén se equivoca: no primeiro que se fixo, un dos seus once achados era falso.
4. **Despois cóntallo á persoa** en poucas liñas. O texto de antes queda gardado para poder desfacer calquera cambio.

A persoa non ten que aprobar nada por adiantado, cunha excepción: antes de retirar un criterio porque parece que xa non o segue, pregúntaselle. Ademais, as súas citas non se retocan.

## A revisión semanal

Unha vez por semana, o repaso revisa ademais o perfil enteiro:

- **Coloca cada entrada da bandexa** no seu sitio. Se o criterio xa estaba, non se engade; se contradí outro, corríxeo; se é novo, vai ao núcleo ou a un anexo.
- **Busca criterios repetidos**, contradicións e puntos mal situados.
- **Mide cada documento**, que ten un máximo e un obxectivo máis baixo. Ao superar o máximo recórtase ata o obxectivo, para deixar marxe e non ter que recortar cada día.

| Documento | Máximo | Obxectivo |
|---|---|---|
| Núcleo do perfil | 6 500 palabras | 5 500 palabras |
| Cada anexo | 2 000 palabras | 1 600 palabras |
| Índice das notas | 1 000 palabras | 800 palabras |

Se a bandexa pasa de 800 palabras antes de que toque a revisión, o repaso coloca as súas entradas ese mesmo día.

## O resultado esperado

Nas probas que publicou Anthropic, un wiki construído cun proceso deste tipo fixo que o axente pasase de responder ben [o 13 % das preguntas ao 48 %](https://www.anthropic.com/research/components-of-agent-memory) sobre un conxunto de documentos.
