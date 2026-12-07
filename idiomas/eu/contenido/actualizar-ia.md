# Memoria hedatuaren eguneraketa

Lehendik muntatutako memoria bat eguneratzen duen AA agentearentzako
jarraibideak. Pertsonarena den guztia (profila, oharrak, zereginak, proposamenak
eta konfigurazioa) mantendu egiten da.

## 1. Zer dagoen jakin

Bilatu memoriaren karpeta. Agentearen jarraibide orokorrek esaten dute zein den
(`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` edo `~/.gemini/GEMINI.md`).

- **`memoria.py` eta `configuracion.json` baditu**, jarraitu bigarren puntuan.
- **Blogeko artikulutik abiatuta muntatu bazen**, jarraitu hirugarren puntuan.
- **Memoriarik ez badago**, jarraitu `MONTAJE.md` fitxategiko urratsei.

## 2. Bertsio batetik bestera

1. Alderatu `python3 MEMORIA/memoria.py --version` aginduak ematen duen bertsioa
   `piezas/memoria.py` fitxategikoarekin. Berdinak badira, esan pertsonari eta
   amaitu.
2. Irakurri `NOVEDADES.md` fitxategian pertsonarena baino berriagoak diren
   bertsioak: bakoitzak esaten du zer aldatzen den eta zerbait egin behar den.
3. Gorde `MEMORIA` karpetaren kopia bat beste karpeta batean, `datos/` gabe.
4. Ordeztu `MEMORIA/memoria.py` fitxategia berriarekin. Pertsonak edo agente
   batek aldatu bazuen, eraman aldaketa hori berrira, oraindik behar bada.
5. Alderatu `instrucciones-generales.md` eta `repaso-instrucciones.md`
   fitxategiak `piezas/plantillas` karpetakoekin; azken horietan, `{MEMORIA}` eta
   `{PYTHON}` bide-izenak dira. Gehitu berria dena, pertsonari egokitu zaiona
   kendu gabe. Ez ukitu gainerako txantiloiak.
6. Jarri bertsio berria `configuracion.json` fitxategian, exekutatu `conectar`
   eta gero `comprobar`, eta konpondu «FALTA» gisa agertzen dena.
7. Kontatu pertsonari, hiru lerrotan, zer aldatu den harentzat.

## 3. Artikuluarekin muntatutako memoria batetik

Bakoitza desberdina da, muntatu zuen agenteak programatu baitzuen.

1. Egin inbentarioa: non dauden profila, sarrera-ontzia, oharrak, egiteke dauden
   zereginak, bilatzailea, errepasoa eta hura abiarazten duen programatutako
   ataza. Gorde kopia bat.
2. Esan pertsonari zer duen, zer irabaziko lukeen aldaketarekin eta hark duen
   zerbaitek hemengoak baino hobeto funtzionatzen duen. Jarraitu ados badago
   bakarrik.
3. Muntatu karpeta berria `MONTAJE.md` fitxategiari jarraituz, eginda dagoena
   saltatuta, eta eraman bertara profila, sarrera-ontzia, eranskinak, oharrak eta
   zereginak, testua aldatu gabe. Profila, `perfil/nucleo.md` fitxategira.
4. Pertsonaren memorian hobeto funtzionatzen duena mantendu egiten da, egokituta.
5. Kendu lehengo programatutako ataza eta abisuak, errepasoa bi aldiz egin ez
   dadin. Utzi fitxategi zaharrak dauden lekuan, pertsonak ezabatzeko esan arte.
6. Exekutatu `comprobar` eta kontatu pertsonari emaitza.
