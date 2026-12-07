# Updating Expanded Memory

Instructions for the AI agent that updates an existing memory. Everything that
belongs to the user (profile, notes, tasks, proposals and configuration) is kept.

## 1. Find out what there is

Look for the memory folder. Its location is given in the agent’s general
instructions (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` or
`~/.gemini/GEMINI.md`).

- **If it has `memoria.py` and `configuracion.json`**, continue at section 2.
- **If it was set up from the blog article**, continue at section 3.
- **If there is none**, follow `MONTAJE.md`.

## 2. From one version to another

1. Compare `python3 MEMORIA/memoria.py --version` with the version of
   `piezas/memoria.py`. If they are the same, tell the user and stop.
2. In `NOVEDADES.md`, read about the versions later than the user’s: each one
   says what changes and whether anything needs to be done.
3. Save a copy of `MEMORIA` in another folder, without `datos/`.
4. Replace `MEMORIA/memoria.py` with the new one. If the user or an agent had
   changed it, carry that change over to the new one if it is still needed.
5. Compare `instrucciones-generales.md` and `repaso-instrucciones.md` with those
   in `piezas/plantillas`, where `{MEMORIA}` and `{PYTHON}` are paths. Incorporate
   what is new without removing anything that has been adapted to the user. Do
   not touch the other templates.
6. Put the new version in `configuracion.json`, run `conectar` and then
   `comprobar`, and fix anything that comes up as “FALTA”.
7. Tell the user in three lines what has changed for them.

## 3. From a memory set up with the article

Each one is different, because it was programmed by the agent that set it up.

1. Take stock: where the profile, the inbox, the notes, the pending tasks, the
   search tool, the review and its scheduled task are. Save a copy.
2. Tell the user what they have, what they would gain from the change and whether
   anything of theirs works better than what is here. Continue only if they agree.
3. Set up the new folder with `MONTAJE.md`, skipping whatever has already been
   done, and move into it the profile, the inbox, the annexes, the notes and the
   tasks, without changing their text. The profile goes in `perfil/nucleo.md`.
4. Keep whatever works better in theirs, adapting it.
5. Remove the previous scheduled task and reminders, so that the review is not
   done twice. Leave the old files where they are until the user says to delete
   them.
6. Run `comprobar` and tell the user the result.
