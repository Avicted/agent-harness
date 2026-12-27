---
name: handover
description: Saves where the work stands in a short note, so that the user can /clear and a new session continues without the old context. Use when the user asks to hand over, wants to clear or stop for the day, asks whether it is safe to clear, or starts a session with "Continue from" and a handover note.
---

# Handover

A long context makes every request slower and dearer. A good note makes it safe to drop.

## Write the note

1. **Check what would be lost:** running agents and background commands, uncommitted files, stashes and leftover worktrees. Tell the
   user about anything that a new session cannot pick up. Do not commit, stop or remove anything just for the handover.
2. **Write** `~/.local/state/claude-handover/<repository>-<branch>.md`, with `/` in the branch name as `-`. Outside a repository, use
   the folder's name and a short slug of the task. Overwrite the old note of the same branch.

   ```markdown
   # <task>
   Written <date and time>, in <absolute path>, on <branch> at <commit>

   ## Goal
   What the user wants and how we know it is done, in their terms.
   ## Done
   ## Not done
   Uncommitted files and what state they are in.
   ## Decisions
   What was settled and why, above all what the user said.
   ## Dead ends
   What was tried and why it failed.
   ## Next step
   One concrete action, and the command that checks it.
   ```

3. **Keep it to 40 lines.** Write what only this conversation knows. Point to commits, files with line numbers, plans and issues
   instead of repeating them. Leave out empty sections. Never write secrets.
4. **Mark what is not verified.** The next session will believe the note.
5. **End** with the lines the user needs, and nothing after them:

       /clear
       Continue from <absolute path of the note>

## Continue from a note

1. Read the note, then compare it with `git status` and `git log`. Where they differ, the repository is right: say what changed.
2. Say in at most five lines what the goal is, where it stands and what the next step is.
3. Go on with the next step. Ask first only if the note leaves a decision to the user. A time limit in the note is not a new limit.
