# buildgraph

Reads Makefile-like dependency specifications: one rule per line, `target: dep1 dep2 ...`; `#` starts
a comment; a dependency without a rule of its own is a source file and is not built.

`python -m buildgraph.cli SPEC targets` lists the targets that have a rule.

## Build order (planned)

`build_order(spec_text, goal)` returns the list of targets to build for `goal`:
- only targets with a rule that `goal` depends on, directly or indirectly, plus `goal` itself;
- every target comes after all of its dependencies;
- among targets that could come next, the alphabetically smallest comes first;
- an unknown `goal` raises `KeyError`;
- a dependency cycle raises `CycleError` (defined in `buildgraph/order.py`, a subclass of `ValueError`)
  whose message is the cycle, e.g. `a -> b -> a`, starting from its alphabetically smallest target.

`python -m buildgraph.cli SPEC order GOAL` prints the order, one target per line; on a cycle it prints
`cycle: <message>` to standard error and exits with status 1.
