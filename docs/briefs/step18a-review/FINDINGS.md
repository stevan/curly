# The adversarial review of step 18a's proposal (2026-12-02)

A reader who did not write the proposal (`PLAN.md`, "18a, the
proposal"), given it, D344, T847 to T860 and perl 5.42, asked for a
program the rules accept, a closed world runs, and perl prints
otherwise. Each directory here holds a finding's files and a `run.sh`
with the exact command (`CURLY_PERL`, and `CURLY_PERL_ROLES` for
`f4-role-file`); the proposer reran every one before recording it. What
each means and its way out is its row of `TRAPS.md`, "Found by the
review of step 18a's proposal", and the proposal's "What the review
found".

| Finding | Kind | Directory | Trap |
|---|---|---|---|
| 1. A sub `Point` of package `Geo` takes `Geo::Point->new` | WRONG | `f3-sub-vs-class/` | T861 |
| 2. `use open` is in force from where perl compiles it, for every file after; for `open()`, by file | WRONG | `f1-open-order/`, `f2-open-lexical/`, `p1-pragma-scope/` | T862, T863 |
| 3. A role's method from another file keeps that file's lexicals, package and names | WRONG | `f4-role-file/` | T864 |
| 4. `main::f` in a main file with a `package` line | WRONG | `q2-main-with-package/` | T865 |
| 5. `Name.pmc` is loaded for `Name.pm` | WRONG | `n1-pmc/` | T866 |
| 6. `-I lib` searches `lib/5.42.0/x86_64-linux`, `lib/5.42.0`, `lib/x86_64-linux` first | WRONG | `h2-subdirs/` | T867 |
| 7. A file under `-I` that perl's own preamble loads (`open.pm`, `strict.pm`) | WRONG | `h1-case/` | T868 |
| 8. How perl spells a module's path for each spelling of `-I` | WRONG | `f8-paths/` | T869 |
| 9. The `die`'s tail: the handle's suffix, the line of the `;`, the exit status | STDERR | `l1-tail-stdin/`, `f7-tail/` | T870 |
| 10. `1;` is refused today as a useless constant | AMBIGUOUS | `g1-true/` | T871 |
| 11. A module's lexicals end with its statements; handles close then | faults where perl runs | `m1-file-scope-ends/` | T872 |
| 12. `package main { }`, `package UNIVERSAL { }`: a package's name unconstrained | WRONG on one reading | `o1-package-main/` | T873 |
| 13. `Name::f(...)` of a class's sub or method | AMBIGUOUS | `q1-class-sub-as-function/` | T874 |
| 14. Once by name or by path; `__PACKAGE__->m`, `__PACKAGE__ =>`; `return` in a module | AMBIGUOUS | `f9-package/`, `j1-return/`, `k1-last-stmt/` | T875 |
| 15. The harness: `perl -c` runs a module's statements; the choice of oracle reads one file; the run's directory; `Warned.pm` | the checks | `f7-tail/` | the proposal, "How it is built" |

Found sound: the order of running, diamonds and a module reached twice;
a module's own subs and classes declared below their use; qualified
calls in every position (tried today with `main::f`); the special names
of subs, already refused; 110 capitalised names of perl's own as the
program's files, on Linux; a `die` at load in each shape but finding
9's; `exit` and `warn` at load; `__PACKAGE__` in a string, an anonymous
sub, a field's default. Every refusal in the proposal's table can be
found as the program compiles. One thing was simulated and not run: the
case-insensitive file system of a Mac (finding 7).
