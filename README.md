# Agent Harness

My public playground for agent skills, rules and the harness that runs them.

AI agents are good at making code work. They are less good at asking **"does this code need to exist?"** The aim here is the
smallest safe, justified change that satisfies the requirements.

## Skills

| Skill | Use it to |
| --- | --- |
| [`/rgrv`](skills/rgrv/SKILL.md) | Implement or change something: discover, reuse, RED → GREEN → REDUCE → VERIFY |
| [`/deslop`](skills/deslop/SKILL.md) | Remove complexity a project has already accumulated, with evidence before deletion |
| [`/low-level`](skills/low-level/SKILL.md) | Write systems, embedded and GPU code that serves the hardware |
| [`/short-branches`](skills/short-branches/SKILL.md) | Work with one task, branch, worktree and session at a time, and a lock around heavy jobs |
| [`/tech-lead-review`](skills/tech-lead-review/SKILL.md) | Review a PR or branch and get one verdict: Approve, Request changes or Rethink |
| [`/write-requirements`](skills/write-requirements/SKILL.md) | Turn an idea into a requirement an agent can finish while you are away |

`rgrv`, `deslop` and `low-level` work with any language and agent. The rest is written for Claude Code.

## Rules

- [`engineering.md`](rules/engineering.md): my defaults for code, commits, Make, pre-commit and Docker. Change them to fit your own.
- [`fifteen-minutes.md`](rules/fifteen-minutes.md): an agent stops 15 minutes after your last message, or at the limit you write in
  it, such as `for max 52min`. The hook [`fifteen_minutes.py`](hooks/fifteen_minutes.py) enforces it.

## Unattended runs

```sh
~/.claude/skills/write-requirements/scripts/unattended.sh <minutes> <worktree name> <requirement file>
```

Runs one Claude Code agent on a committed requirement in its own worktree, and stops it and everything it started when the time is
up, after 60 minutes at most.

## Install

For Claude Code, from this folder. This overwrites installed copies of the same files:

```sh
mkdir -p ~/.claude/skills ~/.claude/rules ~/.claude/hooks
cp -a skills/. ~/.claude/skills/
cp rules/*.md ~/.claude/rules/
cp -a hooks/. ~/.claude/hooks/
```

To enforce the time limit, register `~/.claude/hooks/fifteen_minutes.py` in `~/.claude/settings.json` for `UserPromptSubmit` and
`PreToolUse`.

For another agent, copy the skills you want into its skills folder. Keep `rgrv`, `deslop` and `short-branches` next to
`tech-lead-review`, which reads them.

The `short-branches` lock needs `flock`, which macOS does not have. Unattended runs need Linux with systemd.

## License

See [LICENSE](LICENSE).
