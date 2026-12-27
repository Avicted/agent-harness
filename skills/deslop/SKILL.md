---
name: deslop
description: Systematically reduce unnecessary complexity, duplication, abstractions, dependencies, files, and code in an existing project while preserving behavior and avoiding unnecessary refactoring. Use when an existing codebase has accumulated AI-generated or other implementation slop.
---

# DESLOP - Evidence-Based Complexity Reduction

> **Make the existing system simpler, smaller, clearer and easier to maintain while preserving its behavior.**

This is not a rewrite, and the goal is not "as small as possible". Remove complexity that cannot justify its existence. Existing code is
not necessary merely because it works, and not unnecessary merely because it is ugly.

**Scope:** on a PR branch, only what the branch changes. Touch code outside it only with a clear explanation, by the same rules.

## Two principles

**Preserve behavior.** APIs, contracts, data formats, errors, side effects, configuration, integrations and backwards compatibility
stay as they are, unless a change is explicitly required.

**Evidence before deletion.** "I don't see why this exists" is not evidence. Look at references and call sites, tests, configuration,
the build, documentation, runtime use and similar implementations until you can say "I have sufficient evidence that this is
unnecessary". If you cannot, leave it and report it.

## 1. Establish a baseline

Learn the structure, conventions, build and tests. Run the existing validation and record the result, with failures that were there
before you. Do not start deleting until you know what works today.

## 2. Look for the signals

A signal is a reason to investigate, never a reason to delete.

| Signal | Looks like |
| --- | --- |
| Dead weight | Unused code, files, configuration, scripts or dependencies; unreachable branches; committed build output |
| Duplicates | Helpers, validation, fixtures, configuration or libraries that do what something else already does |
| "Just in case" | Code, options or extension points for requirements nobody has |
| "Enterprise" abstraction | Interfaces, factories, adapters or injection around one trivial implementation |
| Wrapper proliferation | Layers and functions that only pass arguments on |
| Configuration explosion | Settings where a constant or the existing mechanism would do |
| Defensive overengineering | Validation and error handling for cases that cannot happen |
| Generic for no reason | Code more general than its actual uses |
| Reinvention | Custom code for what the language, platform or a present dependency provides |
| Needless work | Conversions, state, temporary values and transformations that change nothing |
| AI-shaped comments | Comments that repeat the code instead of saying why; em dashes |
| Test ceremony | Large fixtures, mocks or helpers around small behavior; tests of implementation details |

## 3. One reduction at a time

Start with what is clearly unnecessary, easy to prove, low in risk and high in impact. For each candidate:

1. Search all references and find what behavior depends on it.
2. State the evidence that it can go or be simplified.
3. Make the smallest possible change.
4. Run the relevant tests, static analysis and build; broader validation when the risk is higher.
5. Read the diff. Keep the change only if behavior is still correct.

Do not mix unrelated reductions in one opaque change. While you work:

- **Duplicates:** pick the canonical implementation and move callers to it. Two similar pieces of code are not automatically a reason
  for a new abstraction.
- **Abstractions:** ask whether it provides meaningful behavior or merely moves code. Some exist for valid architectural, testing,
  ownership or compatibility reasons; line count alone is no reason to collapse one.
- **Dependencies:** check every use, the replacement, and compatibility first. A lower count is not a goal.
- **Tests:** maximum confidence with minimum complexity. Never remove coverage because a test is verbose.
- **Code:** obvious, idiomatic and consistent with the project beats clever.
- **Architecture:** last, only when the same complexity repeats because of it, and then the smallest structural change with a
  meaningful maintenance benefit.

## Stop when going on would mean

- guessing about behavior, or changing a public contract
- a significant redesign or broad behavioral change
- losing a useful abstraction, readability, security or maintainability
- adding more complexity than it removes

## Done when

- [ ] Behavior is preserved, and validation is no worse than the baseline.
- [ ] Every deletion has evidence behind it, and you can say what it was.
- [ ] Every remaining suspicious layer, helper, dependency and setting has a defensible reason to exist, or is reported as unproven.
- [ ] The diff is focused and understandable, with no unrelated feature work.
