---
titulo: The project wiki
resumen: The third layer consists of documents inside each project, which all the agents read on entering it.
---
The third layer consists of **documents inside each project**, in the same folder as its code or content. They are updated in the same change as whatever they describe, so they do not go out of date as easily as a copy kept elsewhere.

## The documents in each project

- **The AGENTS.md file** contains the information needed to work on the project: how it is tested, where it is published or what should not be forgotten. It is an [open format](https://agents.md/) maintained by the Agentic AI Foundation, part of the Linux Foundation, and agents read it on entering the folder.
- **ADRs**, short for *Architecture Decision Records*, keep the reason for each important decision and the alternatives that were ruled out. The format was proposed by Michael Nygard in [“Documenting Architecture Decisions”](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions), and the guide [Responsible vibe coding](https://vibe-coding-educativo.github.io/vibe-responsable/en/capitulo-7.html) explains how to use them when programming with AI.

A project does not have to be a piece of software: it can also be a folder with the materials for a course or the paperwork for an official procedure.

## The project map

Above all of these there can be a map, with an entry for each project that records its status, its topics and the links to its documents. The agent can then say which project dealt with a given matter without opening them all. It is the same idea that Andrej Karpathy describes in [“LLM Wiki”](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f): a set of linked text files that the AI itself keeps up to date.
