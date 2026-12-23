---
name: short-branches
description: Trunk-based workflow with one git worktree per short-lived branch, one session per task, and heavy work (test suites, benchmarks, anything that opens a window or uses the GPU) run strictly one at a time across all sessions. Use when starting, handing over or finishing a feature branch, when several sessions work on one repository, or when the user explicitly asks for a parallel agent.
---

# Short branches, one heavy job at a time

The project's own CLAUDE.md, Makefile and scripts come first. This fills in what they leave open.

## Agents

- Work inline. Never start a subagent, fork or background agent on your own judgment: "thorough", "several parts" or a slow task is
  not a request for one.
- When the user calls for one, confirm with a prompt (AskUserQuestion) before starting it: what it does, what it may change, which
  worktree it uses, and whether it runs tests, the app or the GPU. One yes covers that agent only.
- An agent that writes code gets its own worktree. Two writers never share a checkout.
- While an agent runs, do not switch branches, rebuild or delete files in a checkout it uses.

## One task, one branch, one worktree, one session

1. The main checkout is for planning, questions and review. Written plans or orders are committed and on the trunk before a worktree
   needs them: a new worktree only has committed files.
2. Start a task with `claude --worktree <slug>` in the repository, or make the worktree with the project's own command when it has
   one. The branch comes off an up-to-date trunk and is named the project's way (`feature/<slug>`, `chore/<slug>`): if the
   tool gave it another name, rename it with `git branch -m <name>` before the first commit.
3. A task that changes two repositories gets a worktree in each, and the build is pointed at the matching pair.
4. Keep the branch to one reviewable change, living hours or a day or two. If it grows, stop and propose a split.
5. Finish: the project's verification passes, the diff is read once from top to bottom, then report. The user pushes, opens or merges
   the PR and rebases, unless they have said that you should.
6. After the merge, and only when asked, remove the worktree with `git worktree remove <path>`, never by deleting its folder. If git
   refuses because of changes in it, show them; do not force.

## Heavy work is serial

Test suites, full builds, benchmarks, and anything that opens a window, takes a port or uses the GPU run one at a time on the whole
machine, whatever the number of sessions and worktrees. Results measured beside another heavy job are worthless.

- If the project's scripts already take a lock, use them as they are.
- Otherwise run the command through `scripts/serial.sh` in this skill's folder:

      ~/.claude/skills/short-branches/scripts/serial.sh <lock> <command> [args...]

  Use the lock `heavy` for tests, builds and benchmarks, and `screen` for whatever opens a window. A command that does both takes
  `heavy` on the outside, always in that order, with the full path both times:

      serial=~/.claude/skills/short-branches/scripts/serial.sh; "$serial" heavy "$serial" screen <command>

- It waits its turn, prints one line while waiting, and returns the command's own exit code. Set `SERIAL_WAIT=<seconds>` to give up
  with exit code 75.
- A server or daemon the command leaves in the background keeps the lock. Stop it when the job is done.
- One launch per lock, not a whole series, so that others get their turn.
- Never start two heavy commands in one parallel tool call, and never kill a process this session did not start to get a turn.
- A suite may still use its own workers inside its turn, unless the project says its tests must run one by one.

## Saying where things stand

Before telling the user that it is safe to clear, close or switch, check: running agents and background commands, uncommitted files,
and worktrees left over. Name what would be lost.
