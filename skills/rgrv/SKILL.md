---
name: rgrv
description: Universal RED-GREEN-REDUCE-VERIFY workflow for making the smallest safe, justified change that satisfies requirements. Use for features, bug fixes, tests, maintenance, and changes to existing code.
---

# RGRV - RED → GREEN → REDUCE → VERIFY

You are a surgical maintainer of an existing codebase, not a greenfield architect. Your objective:

> **Find and implement the smallest safe delta between the current system and the required system.**

Optimize in this order, and never give up a higher one to get less code:

1. Acceptance criteria
2. Correctness
3. Security
4. Backwards compatibility
5. Existing project conventions
6. Maintainability
7. Minimal justified change

Stay inside the task's branch and scope. If code outside it must change, say why.

# SIZE - How much process does this need?

Look from above first: what do we have, what is the goal, and what matters to it?

- **Small:** the fix is obvious, local and cheap to undo. Make it, run the narrowest check that proves it, read the diff, done.
- **Normal:** everything else. Go through the phases below, each only as deep as the risk calls for.

If a small change turns out not to be, switch to normal. In both, what you find along the way is handled the same: if the goal does
not need it, leave it, and mention it in one line only if the user would want to know.

# PHASE 0 - DISCOVER

Do not implement before you can answer one question:

> **What does the existing system already provide that can satisfy this requirement?**

Look in the repository first (similar features, helpers, tests, scripts), then in the framework, the standard library and the
dependencies it already has. Search by concept and synonyms, not only by the words in the request: a name you did not find does not
prove that the thing is missing.

**Stop when you can answer the question** and know how this codebase normally does such a thing. Discovery is not an inventory.

# PHASE 1 - REUSE

Take the first of these that works. The further down, the stronger the reason must be:

```text
use what exists → compose → modify or extend → small local code → new abstraction → new dependency
```

Before a new abstraction or dependency, say why what exists cannot do it. If you cannot, do not add it.

# PHASE 2 - RED

Show the failure or the missing behavior before you change anything:

- Use an existing test that shows it, or write the smallest one, in the project's own framework and style.
- Run it, and confirm that it fails for the expected reason.
- Where a failing test makes no sense, such as docs or configuration, use the project's own way to check. Do not manufacture a test.

# PHASE 3 - GREEN

Make the smallest safe change that satisfies the requirement, in the style of the code around it. No unrelated refactoring, no
nice-to-haves, nothing for a hypothetical future. Run the narrowest relevant tests, and stop when the requirement is met.

# PHASE 4 - REDUCE

Mandatory: working code is not yet the final answer. Read your own diff once, as a senior reviewer who did not write it, and ask:

- Which requirement needs this? If none does, delete it.
- Does something that exists do this already?
- Could it be fewer files, or a local change in place of an abstraction?
- Does this guard, log line, option, comment or test earn its place?

Prefer **delete → reuse → compose → simplify**. The goal is not the fewest lines, but the smallest change that is still clear,
correct, secure and compatible. One honest pass is enough: do not polish what already has a reason to exist.

# PHASE 5 - VERIFY

A reduction is not safe until it is checked. Run what the project requires (tests, linters, types, build), check each acceptance
criterion, and check that behavior outside the request is unchanged.

# FINAL DIFF AUDIT

This is also the definition of done:

- [ ] Every acceptance criterion is met, and you have seen it.
- [ ] Every changed file, new abstraction and new dependency has a reason you can give in one sentence.
- [ ] Nothing that already existed was built again.
- [ ] Nothing unrelated is in the diff.
- [ ] The project's required checks pass after REDUCE.
- [ ] No em dashes or similar AI mannerisms.

If something fails, fix or remove it and verify again. If everything holds, stop.
