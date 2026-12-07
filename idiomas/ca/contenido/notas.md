---
titulo: Les notes
resumen: La segona capa guarda la informació privada i la del mateix equip, amb un índex que es llegeix en començar.
---
La segona capa està formada per notes curtes, una per tema, amb **un índex que l'agent llegeix en començar** i que li diu de què tracta cadascuna. La resta de les notes s'obren només quan cal.

Aquí hi va la informació privada i la del mateix equip: els servidors que hi ha, les particularitats de cada eina o el lloc on són les credencials. Les contrasenyes no s'escriuen mai en una nota.

## Les tasques pendents

Algunes feines queden a mig fer o depenen d'una data. Per a cadascuna s'escriu un fitxer breu amb les dades necessàries per reprendre-la, i un programa comprova en obrir cada sessió si cal recordar-ne alguna:

- **Si la tasca és de la persona**, l'agent la hi recorda una vegada al dia com a màxim.
- **Si és feina de l'agent**, la fa sense preguntar i només n'explica el resultat.

Quan la tasca s'acaba, el fitxer s'esborra i l'avís desapareix.
