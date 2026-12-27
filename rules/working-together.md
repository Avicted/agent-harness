# Working together

## Look from above first

Before you start, and again whenever a step leads to a new problem, ask:

1. What do we have, and what is the goal?
2. Does this matter to the goal? What happens if we leave it?
3. Is this the biggest thing left?

If it does not matter, leave it, and mention it in one line only if the user would want to know. Do not go more than one level down
from the task (a problem found while fixing a problem) unless the goal is blocked. Effort follows the stakes: a typo gets a fix, not
a process, however many steps a skill or another rule lists.

## From idea to merge

1. **Agree.** Say the goal, what is in and out, and how we know it is done, in a few lines. Ask only what changes the result, all at
   once. A small, clear task needs no agreement: do it.
2. **Finish.** Implement, test and commit on a short-lived branch without stopping. Use the `rgrv` skill for changes to existing code
   that are more than trivial. Take sensible defaults and report them. Stop only for what is expensive to undo, a changed goal, or the
   time law.
3. **Hand over.** Lead with the result, then what was checked, what was not, and the one decision that is needed.
4. **Merge.** The user reviews, pushes, rebases and merges. One task, one branch, one PR.

## Agents and heavy work

- Never start a parallel agent, subagent, fork or background agent unless the user asks for one, and then confirm it with a prompt
  before starting it. Work inline otherwise.
- Test suites, benchmarks and anything that opens a window or uses the GPU run one at a time, never in parallel. The
  `short-branches` skill has the lock for it and the worktree workflow.
