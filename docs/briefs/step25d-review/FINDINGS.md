# The adversarial review of step 25d's proposal (2026-12-04)

A reader who did not write the proposal (`PLAN.md`, "25d: narrowing by
flow"), given it, 25a to 25c as built, perl 5.42, the roles perl and
the compiler, asked for a program in which, by the proposal's words, a
read is narrowed, called a `T`, and at which perl shows the variable
undef, or not of the class.

Nothing of 25d is built, and a narrowed read is refused today. So each
program here is written as it compiles today: the variable left a
`Maybe`, and the read the text would narrow printed with
`defined($m) ? "still" : "gone"`. **`gone`, under perl and under the
compiler alike, at a read the text calls a `T`, is the evidence.**
An `-as-proposed.pl` is the same with `my Int $n = $m;` at the read,
which today's checker refuses. Each program was run by `./run.sh FILE`
(perl on the erasure, the roles perl for a role; the compiler with
`CURLY_TYPE_CHECK_ALL=1`), and every output is in `OUTPUT.txt`, pasted
whole: 163 programs, 25 of them `.pl.txt`, which the parser does not
take and the run says why.

No finding is a hole in 25a: fact 1 of the proposal held against every
write and alias tried (finding 11). Each "hole" is a read the text
would call **proven** at which the value is outside the type, which
under the knob is `internal:` and, once step 26 takes the proven tests
away, is WRONG.

(This file was written by the session that asked for the review, from
the reader's report word for word: the reader's own harness would not
let it write a report file. The programs and `OUTPUT.txt` are the
reader's own.)

| Finding | Kind | Directory | What the text must say |
|---|---|---|---|
| 1. A write in the test itself, after the `defined`: `if (defined $m && !defined($m = undef)) { ... }`; in a `while`'s test, an `elsif`'s, a guard's own test, a guard's `else` or `elsif` | hole | `f1-write-in-the-test/` | A test that has a write of the variable anywhere in it narrows nothing of that variable; nor does a guard statement that has one; and an `elsif`'s test is part of every arm after it |
| 2. A region that is an expression, an arm of `?:` or the right side of `&&`, has no "first statement that has a write" | hole | `f2-expression-regions/` | A region that is an expression and has a write of the variable in it is not narrowed, at all |
| 3. "Reads before that statement are narrowed, and nothing from it on" refuses the table's last row; "the write being the statement's own last act", which compiles it, is no rule, and is false of `$m = keep($m = undef, $m);` | hole, by the reading the table needs | `f3-the-writing-statement/` | One exception, spelt out: a statement that is `$v = E;` or `$v OP= E;`, `E` having no write of `$v`, reads `E` narrowed; every other statement with a write, not at all |
| 4. Q1's "no named sub and no closure has a write of it in its body": a signature's default is not in a body; a method, an `ADJUST` and a field's initialiser are neither | hole, in the wording | `f4-what-a-sub-is/` | "No write of it anywhere but in the statements of the function that declares it, a sub written among them left out" |
| 5. Q5: `$m //= f();` of a sub with no `returns` is "no `Maybe`", an `Any`, and leaves undef; so does an element; `$m //= 5 if $c;` is "a statement" and may not run | hole | `f5-default-assign/` | `E`'s type is under `T` (no `Any`); the statement has no modifier |
| 6. "A statement that leaves when the test fails": an `if` whose second arm leaves; a block that "ends in" `return ... if $quiet;` | wording invites a hole | `f6-guards/` | The guard is the first test of its `if`, there is no `else` or `elsif` (or each leaves), and the block's last statement is a `return`, `die`, `next` or `last` with no modifier |
| 7. "The body of a `while` or `until` whose test narrows": `do { } while (defined $m)` runs first; an `until`'s body has the negation; a `for (;;)`'s third part runs after the body | wording invites a hole | `f7-loops/` | `while (T) { }` and `until (T) { }` with the block after the test, `until` for `!T`; `do { } while` and `for (;;)` named as no region; the modifiers `if`, `unless`, `while`, `until` named as regions or not |
| 8. Q4's list of writes is shorter than D368's (`undef $m`, `chop`, `chomp`, `--`, `substr` of four, a `my` list's own right side, a `sort` block); "the variable" is a declaration, not a name | gap | `f8-writes-and-shadows/` | "A write is each place 25a tests the variable after", with no list; a variable is its declaration |
| 9. Thirteen questions two builders would answer differently | gap | `f9-questions/` | below |
| 10. The table: every row holds | note | `f10-table/` | Nothing |
| 11. What withstood: fact 1, Q6, the loops, `isa` | note | `f11-withstood/` | Nothing; the counts can be cited |

## 1. A write in the test itself (hole)

Q3: "`A && B`: what `A` narrows holds in `B`, and both in the branch."
Q4: the narrowing ends "at the first statement **of the region** that
has a write". The test is not in the region. `a-if-test.pl`:

    my Maybe[Int] $m = 3;
    if (defined $m && !defined($m = undef)) { say defined($m) ? "still" : "gone"; }

    --- perl, on the erasure:
    gone
    --- the compiler:
    gone

The block has no write; by the text every read in it is an `Int`
(`a-as-proposed.pl`: perl leaves undef in `my Int $n`). The same
through every region the test opens:

- `b-while-test.pl`: `while (defined($m) && !defined($m = undef) && $i++ < 1) { ... }`: `gone`.
- `c-elsif-test.pl`: `if (!defined $m) { } elsif (defined($m = undef)) { } else { READ }`.
  The `else` is "for the test's negation", the first test's, and the
  write is in the second: `gone`.
- `g-modifier.pl`: `say ... if defined($m) && !defined($m = undef);`: `gone`.
- `h-isa.pl`: `if ($s isa Square && !(($s = Shape->new) isa Square))`: `gone`,
  and `$s->side` in the block would be a call of a method the object has not.
- The rest of a block, whose region begins **after** the guard:
  `d-guard-test.pl`, `return "left" unless defined($m) && !defined($m = undef);`;
  `e-guard-else.pl`, `if (!defined $m) { return "left"; } else { $m = undef; }`;
  `f-guard-elsif.pl`, the write in the `elsif`'s test. Each `gone`, then `end`.

**Amendment.** A test narrows a variable only if the whole test has no
write of it; a guard only if the whole statement has none; and what an
`if`'s first test gives its later arms ends at the first `elsif` test
that has one. (`defined($m = f())` is finding 9's third question: there
the write is before the test, and it is the one shape worth having.)

## 2. A region that is an expression (hole)

Q4 lists "an arm of `?:`; the right side of `&&`, `||`, `and`, `or`"
as regions and ends a region "at the first statement of the region".
An arm has no statement. `a-arm.pl`:

    sub show($p, $q) { return defined($q) ? "still" : "gone" }
    my Maybe[Int] $m = 3;
    say defined($m) ? show($m = undef, $m) : "undef";

    --- perl, on the erasure:
    gone
    --- the compiler:
    gone

`b-and.pl`, `defined($m) && show($m = undef, $m)`, and `c-or.pl`,
`!defined($m) || show(...)`: `gone` both. A builder who reads "the
statement" as the one the arm stands in ends the narrowing "from it
on", which is everything, and then no arm is ever narrowed when its
statement writes, the table's eleventh row among them (finding 3).

And the other way: `d-compiles-today.pl` has `my $r = defined($m) ?
($m = undef) : 0;` and `defined($m) && !defined($m = undef)`, which
compile today. A build that gives the variable the type `Int`
throughout the arm refuses `$m = undef` there: an annotated program
that compiled, refused by a narrowing. **The target of a write has its
declared type, wherever it stands.**

**Amendment.** A region that is an expression is narrowed only if it
has no write of the variable anywhere in it. No order inside an
expression is ever reasoned about.

## 3. The statement that has the write (hole, by the reading the table needs)

Q4 says two things. "Reads before that statement are narrowed, **and
nothing from it on**"; and, of `$m = $m < 3 ? $m + 1 : undef;`, that it
is "read with `$m` an `Int`, the write being the statement's own last
act". By the first, the eleventh row stays refused (`d-row11.pl`:
`$m + 1` is in the statement that has the write). By the second it
compiles, and the second is not a rule: nothing says how a builder
knows a write is the last act. `a-argument.pl`:

    if (defined $m) { $m = keep($m = undef, $m); }

(`keep` prints what its second argument is.)

    --- perl, on the erasure:
    gone

The outer write is the statement's last act; a read before it sees
undef. `b-two-writes.pl`: `$m = pass($m = $u) // (defined($m) ? 1 :
2);` prints `2`. `c-map-twice.pl`: one statement, `my @r = map { my
$was = defined($m) ? "still" : "gone"; $m = undef; $was } (1, 2);`,
the read before the write in source order and after it the second
time round: `still gone`.

**Amendment, and the option argued for.** Keep the first sentence as
the rule, and add one exception that is checked from the tree: a
statement that is exactly `$v = E;` or `$v OP= E;` (no modifier), `E`
having no write of `$v` in it, reads `E` narrowed. That compiles the
eleventh row and `$t += $m`, and nothing in this directory. A block of
`map`, `grep` or `sort` in `E` is `E`.

## 4. Q1: where a sub's writes are (hole, in the wording)

"No named sub and no closure has a write of it **in its body**."
`a-default-of-a-sub.pl`:

    my Maybe[Int] $m = 3;
    sub f($p = ($m = undef)) { return 1; }
    if (defined $m) { f(); say defined($m) ? "still" : "gone"; }

    --- perl, on the erasure:
    gone
    --- the compiler:
    gone

A default is in the signature. `b-default-of-a-closure.pl`, `sub ($p =
($m = undef)) { ... }`: `gone`. And three things that run on a call
and are neither a named sub nor a closure: `c-method.pl` (a method of
a class of the file, the table's fourth row with `method` for `sub`),
`d-adjust.pl` (`ADJUST { $m = undef; }`, run by `K->new`),
`e-field-initialiser.pl` (`field $x = ($m = undef);`, the same). Each
`gone`.

**Amendment.** Say it from the variable's side, which has no list to
be short: a variable is narrowed only if **every write of it is in the
statements of the function that declares it** (the file's, for a
file's), not counting what is inside a sub, a method, a signature, an
`ADJUST` or a field's initialiser written among them.

## 5. Q5: `$v //= E` (hole)

"Narrows `$v` for the rest of the block when `E` is no `Maybe`."

- `a-any.pl`: `sub f() { return undef; } my Maybe[Int] $m; $m //= f();`
  A call of a sub with no `returns` is an `Any` (D368), which is no
  `Maybe`. 25a tests the store against `Maybe[Int]`, and undef passes:
  `gone`. `a-as-proposed.pl`: `my Int $n = $m;` after it holds undef
  under perl.
- `b-element.pl`: `$m //= $h{x};`, an element of a hash with no type: `gone`.
- `c-if-modifier.pl`: `$m //= 5 if $c;`. "A statement of its own" it
  is; it did not run: `gone`. `d-for-modifier.pl`: `$m //= 5 for @e;`,
  `@e` empty: `gone`.

**Amendment.** "When `E`'s type is under `T`, or a `Num` for an `Int`"
(the store's own test then faults on what is not), never an `Any`; and
the statement is `$v //= E;` with no modifier. The option I would
weigh against it: test the store of a `//=` against `T`, not
`Maybe[T]`, when it narrows; then an `Any` is tested where it lands,
as everywhere else, and `$port //= $config{port};` is served. It costs
one test that step 26 cannot take away, at a place that is a typed
store already.

## 6. The guard (wording invites a hole)

"`if (!defined $v) { ...; return ...; }` whose block ends in one of
those."

- `a-elsif-arm-leaves.pl`: `if ($c) { say "c"; } elsif (!defined $m) {
  return "left"; }` and then the read. A builder who takes "an `if`
  with a test whose failing narrows and whose block leaves" takes the
  second arm: `c`, `gone`, `end`.
- `b-return-with-a-modifier.pl`: `if (!defined $m) { say "undef";
  return "left" if $quiet; }`. The block ends in a `return`:
  `undef`, `gone`, `end`.
- `c-return-in-an-inner-if.pl`: the `return` in an `if` that ends the
  block. By the words not a block that "ends in one of those"; it is
  here so the table has it.

What the words withstand, each run: a `die` in a `try` narrows the
rest of the `try`'s block and nothing after it (`e-die-in-try.pl`:
`gone` after); a `return` in a closure leaves the closure
(`f-return-in-a-closure.pl`); a guard in a loop's body narrows that
body (`g-guard-in-a-loop.pl`). `return` and `next` in the block of a
`map` are refused already.

Two gaps, neither a hole. `defined($m) or return "left";`
(`d-or-return.pl`) and `defined $m or die ...;` are how Perl writes
the guard as often as `unless`; by Q3 the `return` is in the region of
`!A` and nothing says the rest of the block is narrowed. And `exit(3)
unless defined $m;` (`h-exit.pl`) leaves as surely as `die`.

**Amendment.** The two shapes exactly: a statement `LEAVE unless T;`
or `LEAVE if !T;`, and `if (!T) { ...; LEAVE; }` with no `elsif` and
no `else`, `LEAVE` a `return`, `die`, `next` or `last` with no
modifier, the block's last statement. Say whether `T or LEAVE;` and
`exit` are among them.

## 7. The loops the text does not name (wording invites a hole)

"The body of a `while` or `until` whose test narrows, each time
round."

- `a-do-while.pl`: `do { READ; $m = undef; } while (defined $m);` is in
  the language, and its body runs before its test: `gone`, with `$m`
  undef from its `my`. `b-do-until.pl` the same.
- `c-until.pl`: `until (defined $m) { READ }`: the body is where the
  test is **false**: `gone`. The text means `until (!defined $m)`, and
  says "whose test narrows".
- `d-for-step.pl`: `for (my $i = 0; defined $m; STEP) { $m = undef; }`.
  Q4 does not list the test of a `for (;;)`; a builder who adds it for
  symmetry narrows `STEP`, which runs after the body's write: `gone`.
- `e-modifiers.pl`: `say $m + 1 if defined $m;`, `... unless ...`,
  `push @seen, $m-- while defined($m) && $m > 0;`. Q4's regions are
  blocks, arms and the right side of `&&`: the statement before a
  modifier is none of them. It is the commonest one-line narrowing in
  Perl, and with `while` it is a region whose statement writes
  (finding 3's rule decides it).

**Amendment.** Name each: `while (T) BLOCK`, `until (T) BLOCK` for
`!T`; `STATEMENT if T`, `unless`, `while`, `until`, by finding 3's
rule; `do BLOCK while` and `do BLOCK until` are no region; a
`for (;;)`'s test narrows its body and not its third part, or nothing.

## 8. The list of writes, and what "the variable" is (gap)

Q4: "A write is what 25a tests after (D368): an assignment, `OP=`,
`++`, `s///`, `tr`, a list assignment." The first half is right and
the list is shorter than it. Each of these compiles today on a
`Maybe` variable inside `if (defined $m)`, and the first seven leave
it undef (`gone`):

`undef $m;` and `undef($m);` (`a`, `b`); `$m = <STDIN>;` at the end of
input (`d`); `($x, $m) = (1);`, a list too short (`e`); `($m, $u) =
($u, $m);` (`f`); `my ($x, $y) = (1, $m = undef);`, a write on the
right of another variable's `my` (`g`); a write in the block of a
`sort` (`h`). And those that write and leave it defined: `chop`,
`chomp` (`c`), `substr` of four arguments (`m`), `--` (`n`).

"The variable" is a declaration. `i-shadow-block.pl`: an inner `my
Maybe[Int] $m = undef;` in a block is no write of the outer, whose
narrowing goes on after the block (`inner gone`, `still`).
`j-shadow-in-region.pl`: `if (defined $m) { my Maybe[Int] $m; READ }`:
the read is of the inner, which nothing tested: `gone`.
`k-shadow-from-itself.pl`: `my Maybe[Int] $m = $m; $m = undef;`.
`l-catch.pl`: `catch ($m)` is another `$m`. A build that keys a
narrowing by name fails the second; the resolver's numbers are the
key, and the text should say so. (`my $m` twice in one scope is
refused already.)

**Amendment.** Drop the list: "a write is every place 25a tests the
variable after, and `undef $v`", held by the generated table having a
row for each of D368's writes.

## 9. Questions the text must answer (gap)

Each is a place two builders would build different things. The
programs are what perl does at each.

1. **The false branch of `A || B`, and of `A && B`.** Q3 gives `A ||
   B` only "what `!A` narrows holds in `B`". `if (!defined($m) ||
   !defined($k)) { ... } else { both defined }` (`a-or-false-branch.pl`)
   and `return 0 if !defined $m || $c;` need: false of `A || B` is
   `!A` and `!B` both. `unless (defined($m) && defined($k)) { READ }`
   (`b-unless-and.pl`: `$m` is defined there, `$k` is not) needs:
   false of `A && B` is nothing. Say both.
2. **The tree's `not`.** `if (not defined $m && $c)` is `not((defined
   $m) && $c)` (`c-not-and.pl`: the block runs with `$m` undef). Right
   if read from the tree; a row for the table.
3. **`defined($v = E)`.** Q3 has `defined $v` and `defined($v)` alone.
   Q6 (b) says of `while (defined(my Maybe[Str] $line = <STDIN>))`
   that "Q3 narrows it in the body": by Q3's words it does not. It is
   the queue's loop too, `while (defined(my Maybe[Int] $x = shift
   @q))`. If it narrows, it is the one test with a write in it
   (finding 1), sound because the write is before the `defined`;
   `d-defined-of-an-assignment.pl`, `defined($k = $m = g())`, is what
   its rule must not take for a test of `$m` alone going right by
   luck. `defined($m // $k)` (`e-`) tests neither.
4. **Truth, of which types.** "Of a `Maybe[C]` or a `Maybe` of a
   reference ... not of a `Maybe[Int]` or a `Maybe[Str]`": `Num` and
   `Bool` are not said (no, by the reason given), nor `CodeRef` (yes).
   `f-truth.pl`: an object, `[]`, `{}` and `sub { 0 }` are all true,
   overloading being cut.
5. **`isa` of a class not under the variable's type.** `my
   Maybe[Square] $q; if ($q isa Shape)` (`g-isa-maybe.pl`: true only
   of a defined one) could narrow to `Square`; by the words it narrows
   nothing. `my Named $r; if ($r isa K)`, `K` not doing `Named` and a
   class under it doing it (`h-does-and-role.pl`: `isa K` is true):
   nothing by the words, or "of both" as `does` has. A class with
   nothing in common (`i-isa-unrelated.pl`): nothing, or refused as a
   test that cannot be true.
6. **"Of both."** A type that is a class and a role is a new kind of
   type in `types.ts`, where a type is one mask and one class (D367).
   Say what it is when written to a place (`my Named $n = $k;`
   accepted, `my L $l = $k;` not), in a message, and whether two
   `does` tests make three.
7. **A block of `map`, `grep`, `sort`: a sub, or not?** To Q1 ("no
   closure has a write"), a write in one would make the variable never
   narrowed; to Q4 ("does not go into a sub written in the region") a
   read in one would not be narrowed. They run where they stand:
   neither, by finding 3's and 8's programs. Say so.
8. **Where a narrowed read is tested (Q7).** Today every test is after
   a store or at a place (`Types.after`, `decls`, `returns`, `calls`);
   "every read the checker narrowed is tested" is a test at an
   expression that lands nowhere typed (`say $m + 1`, `"$m"`,
   `$m->side`). That is the generator's work and not only the type
   pass's ("all of it in the type pass"). If instead a read is tested
   only where it lands, the knob does not see a narrowing that
   outlives a write unless the value reaches a typed place, and the
   table's programs must each put it in one.
9. **No annotated program that compiles today is refused.** The text
   promises it of a program with no annotation. A narrowed type is
   under the declared one, so a read is never newly refused; the
   target of a write is the risk (finding 2), and `j-compiles-today.pl`
   (`$m // 0` and `defined $m` again inside the region) is the other
   shape to hold. Say it, and hold it by compiling every annotated
   file of the tree before and after, as 25c's review counted its.
10. **D376.** "What it is for" lists "a read of a typed container's
    element wants `//`" among the lines 25d ends, and "Left alone" has
    the element. `LANGUAGE.md` loses that "until" only by `my
    Maybe[Int] $e = $a[0]; if (defined $e)`. Say which.
11. **A variable a sub writes: the message.** "The refusal that
    results says why": the refusal is 25a's, at the read, of a
    `Maybe[T]` at a `T`. Whether the checker looks for a test "in
    scope" to say why is a second analysis; say how far it looks.
12. **Q4's "source order" in an `if`'s arms.** `if (defined $m) { A }
    else { $m = undef; }`: the `else` is another region, and its write
    is not "in the region" of `A`. Right; a row for the table.
13. **The loop variable.** Q1 narrows "a loop's variable"; it is
    read-only (D110), so no write ends it. `for my Maybe[Int] $v (@a)
    { next unless defined $v; ... }` is the program; say it is meant.

## 10. The table (note)

All eleven rows run as the proposal says (`f10-table/`, `row01.pl` to
`row11.pl`, the second and third given `x`, a newline and `0`): perl's
output and the compiler's refusal or output, word for word where the
proposal quotes them. `row08b.pl` is the eighth row's `$k` alone,
which is refused too, as the row implies and does not say.

## 11. What withstood (note)

- **Fact 1, the ground of everything** (`f11-withstood/writes-25a/`, 32
  programs, a typed `Int` or `Str` and a write that might go unseen):
  25a refuses or faults every one that is in the language, and none
  ran to leave a value outside its type: `undef $n`, `chop`, `($n) =
  ...`, `($n = 5) =~ s///` and `tr`, `(my Int $n = 5) =~ s///`, a
  chain of assignments, a write in a signature's default, a field's
  initialiser, the block of a `sort` or a `map`, the code of `s///e`,
  `split` into a list, a loop's binding. A write through `?:`, through
  `($n = 5) = ...`, `++$n = ...`, `($n)++` and `@{[ ]}` in a string is
  not in the language.
- **Every alias** (`aliases/`, 18): a loop's variable and `$_` in
  `for`, `map`, `grep` and the modifier are read-only, refused; `for
  $m (...)` refused; a parameter is a copy (`sig.pl`: `still`); `\$m`
  refused (D370); `local`, `state`, `eval`, `redo`, `each`, `read`,
  `defer`, `finally`, `END` and `DESTROY` are not in the language.
  Nothing writes a typed scalar without naming it.
- **Q6** (`q6/`, 15, each given `x`, a newline and `0`): a closure made
  in the body holds that turn's line, the last one's too, and none sees
  the undef that ends the loop (`clos.pl`, `clos2.pl`, `elsew.pl`:
  perl and the compiler alike); the variable is not in scope after
  (`scope.pl`); a named sub cannot stand in the loop. The shapes where
  perl adds no `defined`, or adds it unseen, are refused already:
  `(my $l = <STDIN>) && ...`, `until`, `for (;;)`, `if`, the modifier,
  a list. `while (my $l = shift @q)` ends at `"0"` (`shiftw.pl`), and
  the text keeps Q6 to a read of a line: right. `-MO=Deparse` shows
  perl adding `defined` for `<STDIN>`, `<$fh>`, `readline`, `glob`,
  `readdir` and `each`, and not for `shift`.
- **The flow** (`flow/`, 17): a narrowing made before a loop whose body
  writes ends at the loop, "counted whole" (`loop-before.pl`: `still`,
  then `gone` the second time round, which the rule does not narrow);
  a guard inside an `if` inside a loop's body narrows that `if`'s
  block alone; `while (defined($m) || ...)` narrows nothing; `!defined
  $m && $c`, `not defined $m and 1`, `defined $m || $c`, `defined $m
  // $c` read from the tree are right; `next` and `return` in a
  `map`'s block and `last` in a bare block are refused.
- **`isa`** (`isa/`, 5): a write in the region ends it (`write-in.pl`);
  undef `isa` and `does` are false; `isa` of a role and of a class
  named by a value are refused already.
