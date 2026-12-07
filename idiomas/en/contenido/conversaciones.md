---
titulo: The conversations
resumen: The fourth layer consists of the complete conversations, which any agent can search.
---
The fourth layer consists of **the complete conversations, which the agents save to disk**. They are not read in each session, but any agent can search them to recover a specific decision or explanation. They are also the source for the [daily review](repaso.html).

## A shared search tool

Each agent saves conversations in its own way, in different formats and mixed in with the output of its tools. The [memory program](piezas.html) brings them together and, when searched, returns only the relevant parts of the dialogue, with their date and project. The user does not have to use it: they can simply ask the agent how a matter ended up.

The search tool reads conversations from these agents:

| Agent | Versions |
|---|---|
| Claude Code | Terminal and desktop |
| Codex | Terminal |
| Antigravity | Terminal, desktop and editor; the oldest conversations are encrypted and cannot be read |

## How long they are kept

It is worth checking how long each agent keeps conversations. Claude Code, for example, [deletes them after 30 days](https://code.claude.com/docs/en/settings-reference#cleanupperioddays) unless that period is extended in its settings, and the agent that sets up the system takes care of extending it.
