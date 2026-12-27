# Engineering rules, every project

A project's own CLAUDE.md, and the established style of a legacy project, win over these. When an existing repo breaks a rule, say
so and propose a separate change; do not mix the clean-up into the task at hand.

## Code

- Names of variables and functions are descriptive enough that comments are unnecessary. Comment only what is truly surprising, and
  say why, not what.
- Write idiomatic code for the language, unless a legacy project has its own established style: then match that.
- Keep cognitive complexity low. Plain code that a reviewer understands at first reading beats clever code.
- Text files are LF, never CRLF; a new repo gets a `.gitattributes` with `* text=auto eol=lf`. Linux is the default target; Windows
  only where the project says so.
- When low-level code is in scope, use the `low-level` skill before planning, writing or reviewing it, and follow it. In scope:
  systems, embedded, engine, GPU, shader, SIMD, allocator and driver code, and any code whose goal is speed, in any language.

## Life cycle

- Follow the whole SDLC: understand the requirement, plan, implement, test, review, release, maintain. Do not skip from idea to code,
  and do not call work done without its tests and docs.
- All work happens on a short-lived branch named by type (`feature/`, `fix/`, `chore/`, ... or the project's own scheme), never on the
  trunk.
- Commits are small, atomic and follow Conventional Commits. `fix` is only for repairing the product for its end user; a repair to
  tests, CI, tooling or docs is `test`, `ci`, `build`, `chore` or `docs`.
- Never name an AI as author or co-author of a commit: no `Co-Authored-By` line for Claude, even when the repository's older commits
  have one.
- A PR is one small story that is easy to follow: the commits read in order, and the description says what changes for whom and why.

## Make

- Every command to build, test, run, lint or release is a Makefile target. No undocumented commands in a README or in CI.
- The default target is `help`: it prints all targets by category, sorted alphabetically. Each target has one line above it,
  `## build@Build: compile everything`, and `help` is:

```make
.DEFAULT_GOAL := help
## help@Help: show this menu
.PHONY: help
help:
	@grep -hE '^## [^@: ]+@[^:]+: ' $(MAKEFILE_LIST) | sed -E 's/^## ([^@]+)@([^:]+): (.*)/\2\t\1\t\3/' | LC_ALL=C sort | \
		awk -F'\t' '$$1 != category { category = $$1; printf "\n%s\n", category } { printf "  %-24s %s\n", $$2, $$3 }'
```

- A Makefile stays simple: a target with branches, loops or more than a few lines calls a script in `./scripts` (or the folder the
  project already uses), or a better tool for the job.
- Use the machine: builds and other parallel work default to all cores less two, at least one, and can be overridden:
  `JOBS ?= $(shell n=$$(nproc); [ $$n -gt 3 ] && echo $$((n - 2)) || echo 1)`. This is the parallelism inside one job; separate
  heavy jobs still run one at a time (the `short-branches` skill).

## Pre-commit

- Every repo has pre-commit checks, run by `prek` in a development image pinned by digest. Nothing is installed on the host: no
  tools, and no git hooks unless the user asks for them.
- The targets live in `Makefile.pre-commit`, with `FROM_REF ?= origin/<trunk>` and `TO_REF ?= HEAD`: at least `pre-commit-run` (every
  file) and `pre-commit-pr-run` (the range, and its commit messages).
- The least set of hooks: the built-in `pre-commit-hooks` (trailing-whitespace, end-of-file-fixer, check-yaml,
  check-merge-conflict, mixed-line-ending with `--fix=lf`) and hadolint. Add gitleaks, shellcheck, the language's formatter and a
  Conventional Commits check where they apply.

## Docker

- Every image is pinned by digest: `FROM alpine:3.20@sha256:...`, in Dockerfiles, compose files and CI alike.
- Multi-command `RUN` steps are heredocs starting with `set -eu` (without it a failed line does not fail the build), never chains of
  `&& \`.
- Use a VS Code devcontainer where it helps. Its Dockerfile is the one exception to pinning: it may use `:latest`.
