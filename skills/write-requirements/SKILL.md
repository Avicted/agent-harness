---
name: write-requirements
description: Turns an idea, even a vague one, into a requirement an agent can carry out while the user is away. Settles the decisions with the user first, checks the facts in the code, and gives the work provable acceptance checks, a time limit and conditions to stop. Use when the user wants to write or sharpen a requirement, a task, a story or a work order, or to hand work to an agent and leave.
---

# Write requirements

The reader is an agent with nobody to ask. It must be able to **finish, or stop safely with a report, inside a time limit**.

You write the requirement. You do not implement it, and you do not start an agent.

## 1. Find out what is wanted

- Say back in one sentence what will be different, for whom and why. If you cannot, ask that first.
- Read the code before you ask. Never ask what the repository can answer.
- Ask only what changes the result, the most important first, each with your recommended answer. At most five questions in all.
- The time limit is 15 minutes unless the user gives another. Never choose a longer one for them.

## 2. Handle what stays unclear

Vague is allowed; endless is not. Give every open point one of these:

- **Decided:** the user chose, or there is one sensible default. Write it down as a decision.
- **Assume:** cheap to undo. Write the assumption for the agent to follow and report.
- **Explore first:** nobody knows yet. Make it a requirement of its own whose result is an answer, not a product change: the question,
  a time limit, and what to report. The real requirement is written after it.
- **Blocks:** expensive or impossible to undo, such as data, money, security, a public API or anything sent outside. The requirement
  is not ready until the user has decided.

## 3. Write it

Use the project's own format and folder when it has one, and add what is missing from this. Otherwise:

```markdown
# <title>

## Goal
What is different when this is done, for whom and why.

## Facts
What is true in the code today that the work needs, with file:line, checked now.

## Decisions and assumptions
What is settled, and what to assume where it is not.

## Scope
The files or areas to change. What to leave alone.

## Acceptance
Each check is a command and what it must print. List apart what only a person can judge, such as looks, sound or feel.

## Limits
Time: <15 minutes, or the user's own limit>. Attempts at the same problem: 3.
Allowed without asking: <for example, commit on its own branch>. Never: <for example, push, merge, publish>.

## Stop and report if
The conditions that make going on pointless or dangerous.
```

One requirement is one small story. If it does not fit the time limit, split it, and give each part its own acceptance.

## 4. Is it ready?

Say **Ready** or **Not ready**, and why. It is ready only when:

- [ ] No open point is marked "Blocks".
- [ ] Every acceptance check can be run, and you ran those that can run today. Those for new behaviour fail now.
- [ ] The time limit and the stop conditions are written.
- [ ] An agent that has seen only this text and the repository could start.
- [ ] What it needs is there: committed files, tools, permissions, network.

## 5. Handing it over

- **One agent** is the default. Give the user this command to run in the repository. It holds the time limit even if the agent
  forgets it:

      ~/.claude/skills/write-requirements/scripts/unattended.sh <minutes> <worktree name> <requirement file>

  The agent follows `unattended.md`, beside this file. The requirement must be committed and on the trunk first.
- **Several agents** only when the user chooses it. Say whether the work can be split: each agent has its own requirement, branch and
  time limit, no two change the same files, and none waits for another. Say what they would still share, such as the test lock.
  If it cannot be split, say so.
