---
titulo: Las conversaciones
resumen: La cuarta capa son las conversaciones completas, en las que cualquier agente puede buscar.
---
La cuarta capa son **las conversaciones completas, que los agentes guardan en el disco**. No se leen en cada sesión, pero cualquier agente puede buscar en ellas para recuperar una decisión o una explicación concreta. También son la fuente del [repaso diario](repaso.html).

## Un buscador común

Cada agente guarda las conversaciones a su manera, en formatos distintos y mezcladas con los resultados de las herramientas. El [programa de la memoria](piezas.html) las reúne y, ante una búsqueda, devuelve solo los fragmentos del diálogo que tratan de ella, con su fecha y su proyecto. La persona no tiene que utilizarlo: basta con preguntar al agente en qué quedó un asunto.

El buscador lee las conversaciones de estos agentes:

| Agente | Versiones |
|---|---|
| Claude Code | Consola y escritorio |
| Codex | Consola y escritorio |
| Antigravity | Consola, escritorio y editor; las conversaciones más antiguas están cifradas y no se pueden leer |

## El tiempo que se conservan

Conviene comprobar durante cuánto tiempo guarda las conversaciones cada agente. Claude Code, por ejemplo, [las borra a los 30 días](https://code.claude.com/docs/en/settings-reference#cleanupperioddays) si no se amplía ese plazo en sus ajustes, y el agente que monta el sistema se encarga de ampliarlo.
