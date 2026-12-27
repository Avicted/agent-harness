# Agent Harness

How I work with AI agents: the rules, skills and hooks I use every day, in one place. My own needs decide what goes in; copy what
fits yours.

AI agents are good at making code work. They are less good at asking **"does this code need to exist?"** The aim here is the
smallest safe, justified change that satisfies the requirements.

## Skills

In the order of a task: agree on it, finish it, review it. `/deslop` stands apart, for complexity that is already there.

| Skill | Use it to |
| --- | --- |
| [`/write-requirements`](skills/write-requirements/SKILL.md) | Turn an idea into a requirement an agent can finish while you are away |
| [`/rgrv`](skills/rgrv/SKILL.md) | Implement or change something: discover, reuse, RED → GREEN → REDUCE → VERIFY |
| [`/low-level`](skills/low-level/SKILL.md) | Write systems, embedded and GPU code that serves the hardware |
| [`/short-branches`](skills/short-branches/SKILL.md) | Work with one task, branch, worktree and session at a time, and a lock around heavy jobs |
| [`/handover`](skills/handover/SKILL.md) | Save where the work stands, so that you can `/clear` and continue in a fresh session |
| [`/tech-lead-review`](skills/tech-lead-review/SKILL.md) | Review a PR or branch and get one verdict: Approve, Request changes or Rethink |
| [`/deslop`](skills/deslop/SKILL.md) | Remove complexity a project has already accumulated, with evidence before deletion |

`rgrv`, `deslop` and `low-level` work with any language and agent. The rest is written for Claude Code.

## Rules

- [`working-together.md`](rules/working-together.md): look from above before digging in, and how a task goes from idea to merge.
- [`engineering.md`](rules/engineering.md): my defaults for code, commits, Make, pre-commit and Docker. Change them to fit your own.
  The hook [`no_ai_co_author.py`](hooks/no_ai_co_author.py) refuses commits that name Claude as co-author.
- [`fifteen-minutes.md`](rules/fifteen-minutes.md): an agent stops 15 minutes after your last message, or at the limit you write in
  it, such as `for max 52min`. The hook [`fifteen_minutes.py`](hooks/fifteen_minutes.py) enforces it.

## Unattended runs

```sh
~/.claude/skills/write-requirements/scripts/unattended.sh <minutes> <worktree name> <requirement file>
```

Runs one Claude Code agent on a committed requirement in its own worktree, and stops it and everything it started when the time is
up, after 60 minutes at most.

## Measure

`make usage` shows from the local transcripts how large contexts grew, which skills were used and which tool calls were refused, over
the last 30 days or `DAYS=7`. It prints totals only, never what was said.

## Install

For Claude Code, from this folder. This overwrites installed copies of the same files:

```sh
make install
```

`make drift` lists the files that differ from the installed ones, and installed rules and hooks that are not in this
repository. `make` shows every target.
`make pre-commit-pr-run` checks a branch before its PR; it needs only Docker.

To enforce the time limit, register `~/.claude/hooks/fifteen_minutes.py` in `~/.claude/settings.json` for `UserPromptSubmit` and
`PreToolUse`.

To keep Claude out of your commits' co-authors, register `~/.claude/hooks/no_ai_co_author.py` for `PreToolUse` with the matcher
`Bash|Write|Edit`.

To get a desktop notification when Claude is done or needs an answer, register `~/.claude/hooks/waiting_notice.py` for `Stop`, and for
`Notification` with the matcher `permission_prompt|elicitation_dialog`. It needs `notify-send`.

To be told when a long context makes `/handover` and `/clear` worth it, register `~/.claude/hooks/context_nudge.py` for `Stop`. Only
you see the message, at 150k tokens and at every further 50k.

For another agent, copy the skills you want into its skills folder. Keep `rgrv`, `deslop` and `short-branches` next to
`tech-lead-review`, which reads them.

The `short-branches` lock needs `flock`, which macOS does not have. Unattended runs need Linux with systemd.

## License

See [LICENSE](LICENSE).
