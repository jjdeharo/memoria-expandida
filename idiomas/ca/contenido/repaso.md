---
titulo: El repàs diari
resumen: Una vegada al dia, un agent rellegeix les converses i proposa correccions a la memòria.
---
Durant el dia, els agents prenen notes amb pressa, enmig de la feina, i algunes surten malament o queden antiquades. **Una vegada al dia, un altre agent rellegeix les converses noves** i les compara amb el perfil, les notes i el wiki. El procés s'inspira en la consolidació dels records durant el son.

## El recorregut del repàs

1. **En engegar l'ordinador**, un programa comprova si el repàs d'aquell dia està fet. Si no ho està i hi ha converses noves, posa en marxa un agent sense pantalla.
2. **L'agent del repàs llegeix i proposa.** Busca criteris que ningú no ha apuntat, notes que ja no són certes, duplicats i informació que hauria de canviar de capa. No canvia cap fitxer: el programa desa la seva proposta en un fitxer, amb el text actual i el proposat en cada punt.
3. **L'agent de la sessió següent comprova cada punt** i aplica els que resulten certs. El repàs també s'equivoca: en el primer que es va fer, una de les onze troballes era falsa.
4. **Després ho explica a la persona** en poques línies. El text d'abans queda desat per poder desfer qualsevol canvi.

La persona no ha d'aprovar res per endavant, amb una excepció: abans de retirar un criteri perquè sembla que ja no el segueix, se li pregunta. A més, les seves citacions no es retoquen.

## La passada setmanal

Una vegada per setmana, el repàs revisa, a més, el perfil sencer:

- **Col·loca cada entrada de la safata** al seu lloc. Si el criteri ja hi era, no s'afegeix; si en contradiu un altre, el corregeix; si és nou, va al nucli o a un annex.
- **Busca criteris repetits**, contradiccions i punts mal situats.
- **Mesura cada document**, que té un límit i un objectiu més baix. Quan se supera el límit es retalla fins a l'objectiu, per deixar marge i no haver de retallar cada dia.

| Document | Límit | Objectiu |
|---|---|---|
| Nucli del perfil | 6.500 paraules | 5.500 paraules |
| Cada annex | 2.000 paraules | 1.600 paraules |
| Índex de les notes | 1.000 paraules | 800 paraules |

Si la safata passa de 800 paraules abans que toqui la passada, el repàs en col·loca les entrades aquell mateix dia.

## El resultat esperat

En les proves que va publicar Anthropic, un wiki construït amb un procés d'aquest tipus va fer que l'agent passés de respondre bé [el 13 % de les preguntes al 48 %](https://www.anthropic.com/research/components-of-agent-memory) sobre un conjunt de documents.
