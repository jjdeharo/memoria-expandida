---
titulo: Com funciona
resumen: L'oblit entre sessions, les quatre capes de la memòria i l'origen de la idea.
---
Un agent treballa amb el seu context, que és el text que el model té al davant en cada moment: les instruccions, la conversa i els fitxers que ha llegit. Quan es tanca la sessió, **aquest context desapareix**, i en la següent cal tornar a explicar el projecte, les correccions i la manera de treballar de la persona.

Les eines ofereixen alguns remeis, com ara un fitxer d'instruccions que es llegeix en començar o una carpeta on l'agent pren notes. Tanmateix, si es carrega tot en començar, el context s'omple d'informació que gairebé mai no fa falta, i si s'apunta sense ordre, les notes es contradiuen, es dupliquen i queden antiquades.

## Les quatre capes

Memòria expandida reparteix la informació en quatre capes segons el moment en què es necessita. Les de dalt són petites i es llegeixen sempre; les de baix són grans i es consulten només quan cal. Un repàs diari rellegeix les converses i manté al dia les altres tres capes.

<!-- capas -->

## Una memòria comuna

A la pràctica, cada sessió és un agent nou: comença sense recordar res i desapareix quan es tanca. Amb aquest sistema rep el que s'ha après en totes les sessions anteriors, d'aquest mateix agent o d'un altre, com ara Claude Code, Codex o Antigravity. **Tots llegeixen el mateix perfil i el mateix wiki, i poden buscar en totes les converses.**

El resultat s'assembla al [col·lectiu Borg](https://ca.wikipedia.org/wiki/Borg_(Star_Trek)) de *Star Trek*, en què molts individus comparteixen una mateixa memòria. Amb tot, cada sessió raona pel seu compte i es pot equivocar, i per això les seves aportacions es revisen abans d'entrar al perfil.

## L'origen de la idea

El 6 de novembre de 2026, Anthropic va publicar un article de Lance Martin, [«The components of agent memory»](https://www.anthropic.com/research/components-of-agent-memory) (els components de la memòria dels agents), que ordena el problema en quatre capes i proposa un procés de consolidació que anomena *dreaming* (somiar). Memòria expandida segueix aquesta estructura, adaptada a un ordinador personal i sense més despesa que la subscripció a l'agent.
