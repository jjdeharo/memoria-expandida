---
titulo: La wiki de los proyectos
resumen: La tercera capa son documentos dentro de cada proyecto, que leen todos los agentes al entrar en él.
---
La tercera capa está formada por **documentos dentro de cada proyecto**, en la misma carpeta que su código o su contenido. Se actualizan en el mismo cambio que aquello que describen, y por eso no se quedan viejos con tanta facilidad como una copia guardada en otro sitio.

## Los documentos de cada proyecto

- **El archivo AGENTS.md** recoge la información necesaria para trabajar en el proyecto: cómo se prueba, dónde se publica o qué conviene no olvidar. Es un [formato abierto](https://agents.md/) que mantiene la Agentic AI Foundation, de la Linux Foundation, y que los agentes leen al entrar en la carpeta.
- **Los ADR**, siglas en inglés de *Architecture Decision Record* (registro de decisiones de arquitectura), guardan el motivo de cada decisión importante y las alternativas que se descartaron. El formato lo propuso Michael Nygard en [«Documenting Architecture Decisions»](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) (documentar las decisiones de arquitectura), y la guía [Vibe coding responsable](https://vibe-coding-educativo.github.io/vibe-responsable/es/capitulo-7.html) explica cómo utilizarlos al programar con IA.

Un proyecto no tiene por qué ser un programa: también lo es una carpeta con los materiales de un curso o con los documentos de un trámite.

## El mapa de proyectos

Por encima de todos ellos puede haber un mapa, con una ficha por proyecto que recoge su estado, sus temas y los enlaces a sus documentos. Así, el agente puede responder en qué proyecto se trató un asunto sin abrirlos todos. Es la misma idea que Andrej Karpathy describe en [«LLM Wiki»](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f): un conjunto de archivos de texto enlazados que la propia IA mantiene al día.
