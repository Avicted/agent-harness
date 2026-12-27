CLAUDE_HOME ?= $(HOME)/.claude
DAYS ?= 30

.DEFAULT_GOAL := help

include Makefile.pre-commit

## help@Help: show this menu
.PHONY: help
help:
	@grep -hE '^## [^@: ]+@[^:]+: ' $(MAKEFILE_LIST) | sed -E 's/^## ([^@]+)@([^:]+): (.*)/\2\t\1\t\3/' | LC_ALL=C sort | \
		awk -F'\t' '$$1 != category { category = $$1; printf "\n%s\n", category } { printf "  %-24s %s\n", $$2, $$3 }'

## test@Test: run the tests of the hooks and scripts
.PHONY: test
test:
	python3 -m unittest discover tests

## install@Install: copy the skills, rules and hooks to ~/.claude, over the installed ones
.PHONY: install
install:
	mkdir -p $(CLAUDE_HOME)/skills $(CLAUDE_HOME)/rules $(CLAUDE_HOME)/hooks
	cp -a skills/. $(CLAUDE_HOME)/skills/
	cp rules/*.md $(CLAUDE_HOME)/rules/
	cp -a hooks/. $(CLAUDE_HOME)/hooks/

## drift@Install: list the files that differ from the installed ones, and installed rules and hooks missing here
.PHONY: drift
drift:
	@scripts/drift.sh $(CLAUDE_HOME)

## usage@Measure: context sizes, skills and refused tool calls of the last DAYS days
.PHONY: usage
usage:
	@scripts/usage.py $(CLAUDE_HOME) $(DAYS)
