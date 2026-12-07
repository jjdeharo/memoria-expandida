---
titulo: The notes
resumen: The second layer holds private information and details of the user’s equipment, with an index that is read at the start.
---
The second layer consists of short notes, one per topic, with **an index that the agent reads at the start** and that tells it what each note is about. The notes themselves are opened only when needed.

This is the place for private information and details of the user’s equipment: which servers there are, the quirks of each tool or where the credentials are kept. Passwords are never written in a note.

## Pending tasks

Some jobs are left half-finished or depend on a date. For each one, a short file is written with the information needed to pick it up again, and at the start of each session a program checks whether there are any that need a reminder:

- **If the task is for the user**, the agent reminds them once a day at most.
- **If it is work for the agent**, it does it without asking and reports only the result.

When the task is finished, the file is deleted and the reminder disappears.
