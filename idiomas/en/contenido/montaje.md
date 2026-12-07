---
titulo: Set up or update the memory
resumen: The requirements, the prompt for setting up the memory for the first time and the prompt for updating an existing one.
---
## Requirements

All that is needed is **an agent installed on the computer**, in its terminal or desktop version, such as Claude Code, Codex or Antigravity. The article [“Consolas de IA: qué son y cómo se instalan”](https://educacion.bilateria.org/consolas-de-ia-en-2026-que-son-como-se-instalan-y-que-cuestan-ahora) (in Spanish) explains which ones there are and how to install them. The memory does not work with web versions, because they cannot read or write files on the computer, which is where the memory is kept.

No server is needed either, since the daily review is carried out when the computer is switched on.

## Set it up for the first time

The prompt is pasted into the agent just once. From then on, the agent creates all the components and asks only for information it has no way of knowing.

<!-- prompt-montar -->

From that moment, every new session uses the memory. The user only has to read the summary of the changes made by the review and ask for any they are not happy with to be undone.

## Update an existing one {#ya-existe}

A memory that is already running is updated with a different prompt. **The profile, the notes and the tasks are kept.** It also works for memories set up from the article [“Agentes de IA con mente colectiva que aprenden mientras duermen”](https://educacion.bilateria.org/agentes-de-ia-que-aprenden-mientras-duermen) (in Spanish).

<!-- prompt-actualizar -->

<!-- version -->

In addition, from version 1.1 onwards, **the memory itself gives notice**. Once a week it checks this website for a new version. If there is one, the agent says so at the start of the session and asks whether to install it. If there is no answer, it repeats the notice once a day. If the answer is no, it does not mention it again until the next version.

The changes in each version are listed in [What’s new](novedades.html), which also says whether updating is recommended.

## Steps the agent follows to set it up

The agent receives these instructions along with the files. There is no need to read them in order to set up the memory, but they show in detail what changes on the computer.

<!-- montaje-ia -->
