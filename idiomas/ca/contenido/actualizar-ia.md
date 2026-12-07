# Actualització de Memòria expandida

Instruccions per a l'agent d'IA que posa al dia una memòria ja muntada. Tot el
que sigui de la persona (perfil, notes, tasques, propostes i configuració) es
conserva.

## 1. Saber què hi ha

Busca la carpeta de la memòria. La indiquen les instruccions generals de l'agent
(`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` o `~/.gemini/GEMINI.md`).

- **Si té `memoria.py` i `configuracion.json`**, continua al punt 2.
- **Si es va muntar a partir de l'article del blog**, continua al punt 3.
- **Si no n'hi ha cap**, segueix `MONTAJE.md`.

## 2. D'una versió a una altra

1. Compara `python3 MEMORIA/memoria.py --version` amb la de
   `piezas/memoria.py`. Si són iguals, digues-ho a la persona i acaba.
2. Llegeix a `NOVEDADES.md` les versions posteriors a la seva: cadascuna diu què
   canvia i si cal fer alguna cosa.
3. Desa una còpia de `MEMORIA` en una altra carpeta, sense `datos/`.
4. Substitueix `MEMORIA/memoria.py` pel nou. Si la persona o un agent l'havia
   canviat, porta aquest canvi al nou si encara fa falta.
5. Compara `instrucciones-generales.md` i `repaso-instrucciones.md` amb les de
   `piezas/plantillas`, on `{MEMORIA}` i `{PYTHON}` són rutes. Incorpora-hi les
   novetats sense treure el que s'hagi adaptat a la persona. Les altres plantilles
   no es toquen.
6. Posa la versió nova a `configuracion.json`, executa `conectar` i després
   `comprobar`, i arregla el que surti com a «FALTA».
7. Explica-li en tres línies què ha canviat per a ella.

## 3. D'una memòria muntada amb l'article

Cadascuna és diferent, perquè la va programar l'agent que la va muntar.

1. Fes inventari: on són el perfil, la safata, les notes, les tasques pendents,
   el cercador, el repàs i la seva tasca programada. Desa'n una còpia.
2. Digues a la persona què té, què hi guanyaria amb el canvi i si alguna cosa seva
   funciona millor que la d'aquí. Continua només si hi està d'acord.
3. Munta la carpeta nova amb `MONTAJE.md`, saltant-te el que ja estigui fet, i
   porta-hi el perfil, la safata, els annexos, les notes i les tasques, sense
   canviar-ne el text. El perfil, a `perfil/nucleo.md`.
4. El que funcioni millor en la seva es conserva, adaptat.
5. Treu la tasca programada i els avisos anteriors, perquè el repàs no es faci
   dues vegades. Els fitxers vells es deixen on són fins que ella digui que
   s'esborrin.
6. Executa `comprobar` i explica-li el resultat.
