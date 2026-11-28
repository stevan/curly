# The oracle check's own tests

`t/checks.py oracle` decides whether a golden test's `.expected` is
right, so everything after step 0 leans on it, and a check that passes
what it should fail looks exactly like a check with nothing to find.
Each file here is a test the check must pass, or must fail in a named
way, and `make checks` runs them all before it looks at a real test.

A fixture is a Perl file (all of Perl is allowed here: these are not
programs of the language), its `.expected`, and a header:

- `# check: ok`: the check must have nothing to say.
- `# check: fails: TEXT`: the check must fail it, and every reason it
  gives must have TEXT in it.

A `fault` fixture also has a `.stdout`: what a compiled program
printed before it stopped. The fixtures can't be compiled, so the file
stands in for the binary. (That the check can compile and run a real
test is tested apart, on `t/000-say.pl`.)

| Fixture | What it is |
|---|---|
| `same-ok` | A good `same` test, with hashes sorted every way the reading rule knows |
| `same-headers` | perl is given the test's stdin, arguments and environment |
| `same-exit` | An exit status that isn't 0, in the `.expected` |
| `same-wrong-byte` | A wrong byte in the `.expected` |
| `same-no-newline` | A missing last newline in the `.expected` |
| `same-exit-missing` | perl exits 3 and the `.expected` doesn't say so |
| `same-warns` | perl warns as it runs |
| `same-warns-compiling` | perl warns as it compiles |
| `same-open-ok` | A character past ASCII, with `use open`: perl prints UTF-8, run plain (D39) |
| `same-latin1-no-open` | `é` without `use open`: perl prints one byte, and the `.expected` has two. With `-CSDA`, which the oracle once passed, the check would pass it |
| `same-wide-no-open` | `☺` without `use open`: perl warns of a wide character. With `-CSDA` it wouldn't |
| `same-died` | perl dies: a `dies` test called `same` |
| `same-prints-for-ever` | A loop that prints without end: perl is stopped at 16 MB of output, not when the checker's memory is full (step 6) |
| `same-perl-refuses` | perl can't compile it |
| `same-seeds` | Sorted, so it reads well, but the order is still perl's |
| `same-unsorted-keys` | One key, so the seeds agree; only reading finds it |
| `same-unsorted-values` | A `sort` in the statement, of something else |
| `same-hash-in-list` | A whole hash in a list |
| `same-short-seeds` | Passes under every short seed, `PERL_HASH_SEED=1` to `300`; only seeds of the full width move its keys |
| `same-tie` | A real sort with a tie in it, which no reading can see |
| `same-hash-counted` | A hash counted, copied, compared for its size and taken as a parameter: no order shows, and the reading rule passes it (step 12) |
| `same-sort-compares-nothing` | `sort { 0 } keys %h`: the sort gives back the hash's order |
| `same-sort-logs` | A comparator that prints the pairs it is given |
| `same-grep-prints` | A block that prints, between a sort and its `keys` |
| `same-keys-sliced` | `(keys %h)[0]`, one key picked before the sort |
| `same-hash-into-an-array` | A hash's values, and the hash, copied into an array that is only sorted or counted (step 12a) |
| `same-hash-into-an-array-shown` | The same, and the array printed once as it is |
| `same-hash-undef` | A hash made empty by `undef`, by name and through a reference (step 16d) |
| `same-hash-undef-shown` | An `undef` beside a hash in a list, which is not of it |
| `same-hash-into-an-array-element` | The same, and one element of the copy read |
| `same-hash-loop-unread` | A loop or a `map` over a hash whose block never reads what it is handed; a hash handed to a sub whose last parameter is a hash (step 12b) |
| `same-hash-loop-read` | The same loops, the value read each way it can be, and a `grep`, which hands its list on |
| `same-hash-to-a-list-parameter` | A hash handed to a sub that takes a list |
| `same-hash-anon-parameter` | A hash as the last parameter of a sub with no name: no order shows (step 14) |
| `same-hash-anon-parameter-shown` | The same sub, whose body prints its hash's keys unsorted: the reading rule fails it |
| `same-hash-in-string` | A hash inside a string that runs code |
| `same-scalar-each` | `scalar(each %h)`, which is a key and not a count |
| `same-scalar-reverse` | `scalar reverse keys %h` |
| `same-sort-one-key` | `sort((values %h)[0])`: a sort of one value |
| `same-sort-variable` | `&$sort(keys %h)`: a variable called sort |
| `same-two-headers` | Two `# args:` lines, which `t/run.sh` and the check read differently |
| `same-env-seed` | `# env: PERL_HASH_SEED=0`, which would turn the seeds off |
| `same-env-machine` | A variable of the machine's the test did not set, `HOME`: perl is not given it (step 21, D220) |
| `same-env-knob` | The collector's knobs are given to perl as to the program (D220) |
| `same-env-path` | `PATH` is `/usr/bin:/bin` for perl and the program on every machine, not the machine's own (the review of step 21a, D223) |
| `same-limit` | A limit that isn't a whole number of seconds |
| `same-cr-header` | A `# kind:` after a carriage return, which only Python takes for a new line |
| `dies-ok` | A good `dies` test |
| `dies-wrong-message` | The wrong message in the `.expected` |
| `dies-lives` | It doesn't die |
| `fault-ok` | A good `fault` test |
| `fault-extra-line` | The program printed a line perl doesn't |
| `fault-perl-refuses` | perl can't compile it, and nothing was printed first |
| `fault-never-ends` | It never ends under perl |
| `fault-no-fault-line` | The `.expected` has no fault line |
| `fault-unsorted` | The reading rule holds for a `fault` test too |
| `fault-warns-compiling` | perl warns as it compiles: a refusal, so no fault test |
| `refused-ok` | A good `refused` test, which perl would run |
| `refused-shape` | A `.expected` that isn't one diagnostic and `exit: 1` |
| `refused-line-zero` | A diagnostic at line 0, column 0 |
| `refused-past-end` | A diagnostic at a line the file doesn't have |
| `kind-unknown` | A kind that isn't one |
| `warns-ok` | A good `warns` test: stdout, then stderr (D149) |
| `warns-exit` | And its exit status, when that is not 0 |
| `warns-perl-warns` | perl warns of an undef as well as the program's `warn`: the marked run sees it |
| `warns-undef` | An undef in `warn`'s list is a warning of perl's |
| `warns-died` | A `warns` test that dies: it is a `dies` test |
| `dies-perl-warns` | A `dies` test in which perl also warns: the hole "The checks themselves" left for step 15 |
| `dies-exits` | A `dies` test that writes to stderr and exits 255 with no `die`: the hole left for step 21 (D220) |
| `fault-warned-ok` | A fault after a `warn`, the warn the start of perl's stderr (`.stderr` stands in for it) |
| `fault-warned-wrong` | A fault after the program wrote to stderr what perl does not |
| `same-heredoc-ok` | A heredoc, a `q{}` and a `qw()` holding an apostrophe, a `%` and the words `keys` and `values`: none is code (step 16a) |
| `same-heredoc-hides` | An apostrophe in a heredoc, and unsorted `keys` after its body: a reader that paired the apostrophe would pass it (step 16a) |
| `same-q-hides` | A `"` in a `q{}`, and unsorted `keys` after it (step 16a) |

When the check changes, break it on purpose and see one of these go
red; when it gains a rule, it gains a fixture that only that rule
fails. Step 0 did this for every rule the check has (stderr ignored,
one seed, short seeds, no reading rule, `perl -c` not run, and so
on), and each turned at least one fixture red.

The second half of this table came from an adversarial review: a
reader given the check and perl, and asked to get a wrong test past
it. It did, sixteen ways. What was cheap to close is closed and has
its fixture here; the rest is in `docs/TRAPS.md`, "The checks
themselves", against the step that brings the construct. Do that
again when the check grows: its author can't see what it misses.

A `.stdout` is honoured only in this directory. Beside a real test it
fails `make checks`.
