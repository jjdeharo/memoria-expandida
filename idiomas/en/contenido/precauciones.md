---
titulo: Limits and precautions
resumen: The privacy of the conversations, backups and the limits of the system.
---
## Privacy

All the memory files are on the computer itself, and the program does not send them anywhere. However, **agents rely on models that run on the internet**: every document they read reaches the company that provides them, just as in any other conversation with them. This includes the profile, in every session, and the day’s conversations, in the review.

The program itself checks this website, **once a week**, for a new version. It only reads the number of the latest version and sends no data about the user or their memory, although GitHub, which hosts the website, may log the connection address, as with any visit. The check can be turned off by asking the agent.

For this reason, it is best not to keep other people’s data in the memory. In the case of teachers, **no student data** should reach an agent, not even through the memory.

## Backups

The profile, the notes, the conversations and the agents’ settings exist only on the computer. They should be included in its backup, which should be encrypted, because the conversations contain everything the agent has read. It is also useful to have written instructions for restoring the system on another computer.

## The limits of the system

- **The profile takes up context.** It is read in every session, and a mistake written in it is repeated in all of them. If it is not measured, it only grows: in the system on which this website is based, the profile reached almost 11,000 words in two months, and once it was divided into core and annexes, the part that is always read fell to around 6,300.
- **The information keeps growing.** Over the following three weeks, the core stayed at around its limit, but the annexes went from some 5,200 words to 15,000. As they are read only when the task calls for it, they add very little to the cost of each session.
- **The review makes mistakes.** Its proposals are checked one by one before they are applied, and any change can be undone.
- **What the review is allowed to do depends on the agent.** With Claude Code and Codex, the review agent can only read. With Antigravity, it works in planning mode, in which it should not change anything, although there is no guarantee that it is prevented from doing so.
- **The review uses part of the usage allowance** included in the agent’s subscription. On days without conversations, it does not run.
