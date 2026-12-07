# Actualización de Memoria expandida

Instrucións para o axente de IA que pon ao día unha memoria xa montada. Todo o
que sexa da persoa (perfil, notas, tarefas, propostas e configuración)
consérvase.

## 1. Saber que hai

Busca o cartafol da memoria. Indícano as instrucións xerais do axente
(`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` ou `~/.gemini/GEMINI.md`).

- **Se ten `memoria.py` e `configuracion.json`**, sigue no punto 2.
- **Se se montou a partir do artigo do blog**, sigue no punto 3.
- **Se non hai ningunha**, sigue `MONTAJE.md`.

## 2. Dunha versión a outra

1. Compara `python3 MEMORIA/memoria.py --version` coa de
   `piezas/memoria.py`. Se son iguais, dillo á persoa e remata.
2. Le en `NOVEDADES.md` as versións posteriores á súa: cada unha di que
   cambia e se hai que facer algo.
3. Garda unha copia de `MEMORIA` noutro cartafol, sen `datos/`.
4. Substitúe `MEMORIA/memoria.py` polo novo. Se a persoa ou un axente o
   cambiara, leva ese cambio ao novo se segue facendo falta.
5. Compara `instrucciones-generales.md` e `repaso-instrucciones.md` cos de
   `piezas/plantillas`, onde `{MEMORIA}` e `{PYTHON}` son rutas. Incorpora o
   novo sen quitar o que se adaptou á persoa. Os demais modelos non se tocan.
6. Pon a versión nova en `configuracion.json`, executa `conectar` e despois
   `comprobar`, e arranxa o que saia como «FALTA».
7. Cóntalle en tres liñas que cambiou para ela.

## 3. Dunha memoria montada co artigo

Cada unha é distinta, porque a programou o axente que a montou.

1. Fai inventario: onde están o perfil, a bandexa, as notas, as tarefas
   pendentes, o buscador, o repaso e a súa tarefa programada. Garda unha copia.
2. Dille á persoa que ten, que gañaría co cambio e se algo seu funciona mellor
   ca o de aquí. Sigue só se está de acordo.
3. Monta o cartafol novo con `MONTAJE.md`, saltando o que xa estea feito, e leva
   a el o perfil, a bandexa, os anexos, as notas e as tarefas, sen cambiarlles o
   texto. O perfil, en `perfil/nucleo.md`.
4. O que funcione mellor na súa consérvase, adaptado.
5. Quita a tarefa programada e os avisos anteriores, para que o repaso non se
   faga dúas veces. Os ficheiros vellos déixanse onde están ata que ela diga que
   se borren.
6. Executa `comprobar` e cóntalle o resultado.
