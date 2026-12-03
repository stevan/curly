# Bends

Step 24's examples (`docs/PLAN.md`, step 24): 54 programs, each written
first as a Perl programmer would write it, then compiled. Where the
compiler refused it, or the program faulted where perl prints on, the
program was bent to the language (D8) and the bend is recorded here:
the Perl, what the compiler said, the decision behind it, what was
written instead, and whether a Perl programmer will resent it. Every
program then prints exactly what perl 5.42 prints, under the test
knobs (a collection at every allocation, poison, a cap of 256 MB), and
its `.expected` is perl's (`t/checks.py oracle`).

This is the first measure of what the language is like to write in,
and it is a floor, not a count: the author had read the language's
Status before writing a line, so the first drafts already left out
`@_`, `local`, `wantarray`, `each`, a bare `$_` in most places, and
`my $x = ... if ...;`, and in five programs wrote round `int` and in
four named a parameter `$a1` before the compiler could say so. Those
are counted below where they are known. A programmer who has not read
the Status will meet more.

What perl does with each construct below is a row of
`docs/briefs/claims24.py` (`python3 docs/briefs/claims.py E24-...`),
run, not remembered: three of the rows were wrong as first written.

Nine later programs are ports, not programs written for the language:
grey-functional, grey-stream and grey-util; grey-tensor, grey-vector
and grey-matrix; and grey-executor, grey-flow and grey-flow-more, from
`stevan/grey-static`. They are counted apart, at the end ("grey-static:
three ports", "grey-static's numeric classes" and "grey-static's
concurrency"), since the code was written for perl by someone who had
not read the Status.

## The count

By decision, the bends in the 54 programs: how many programs met each,
and how many places in them.

| What | Decision | Programs | Places | Resented? |
|---|---|---|---|---|
| `@$r`, `%$r`, `$#$r`, `@{$r}[...]` | D108 | 28 | about 89 | mildly: mechanical, and modern Perl writes the arrow anyway |
| `split`, `=~`, `s///` | built: `=~` and captures at step 19, `split` at 20b, `s///` at 20c | 19 | 26 | yes, by everyone: every text program |
| `int`, `abs` | not yet (step 22) | 11, and 5 written round it first | 21 | yes: the commonest builtin a number program wants |
| `scalar @a`, `scalar keys %h`, `scalar(grep ...)` | step 9's rule, no decision | 11 | 17 | yes: it is how `scalar` is written |
| `eval { }` and `$@` | D20 | 5 | 5 | little: `try` is better, and perl's own now |
| `$a`, `$b` as a parameter or a `my` | D55 | 3, and 4 named round it first | 7 | a little: `sub gcd ($a, $b)` is natural |
| `$_` left out: `say for @a`, `map { ucfirst lc }`, `grep { length }` | D85 | 4 | 4 | a little |
| `... or die ...;`, `... or return ...;` | D56, D146 | 3 | 3 | yes: an idiom of every Perl program that opens a file |
| loop variable read-only, `substr(...) =`, `for (1 .. $#a)` changing `@a` | D17, D81 | 3 | 4 | a little; the freeze caught a real in-place sort |
| a `die` over two lines whose message ends in a newline inside `sprintf` or a join | D150 | 2 | 2 | yes, because the message does end in a newline |
| a string as the end of a range: `'a' .. 'z'`, and `1 .. "7"` | D80, T154 | 2 | 2 | the letters, little; the digit string, yes |
| a list assignment as a value: `my $n = () = f();` | D78 | 2 | 2 | little |
| the store makes what the right side read: `$t[$j][$i] = $m->[$i][$j]` | D114, T249 | 1 | 1 | yes: it is the textbook transpose |
| `$cache{$k} //= $f->(...)` with a code reference on the right | D76, D163 | 1 | 1 | yes: it is the textbook memoiser |
| `$;` | D22 | 1 | 1 | no |
| the comma operator: `$buf = $c, return 'number' if ...;` | D15 | 1 | 3 | no |
| `reverse` where one value is wanted | D84 (16d) | 1 | 1 | a little |
| `sort(LIST)` | D89 | 1 | 1 | yes: `sort letters($w)` is a comparator to perl, so the brackets are what is written |
| a format made of literals joined: `"%4s" . "%4d" x 9` | D124 | 1 | 1 | a little |
| an expression as an index in a string: `"$m[$i - 1]"` | D91 | 1 | 1 | a little |
| `do { ... }` as a value | D58 (later) | 1 | 1 | a little |

**Since** (2026-11-30): D330 took in the first row's forms, `@$r`,
`%$r`, `$#$r`, `$$r[0]` and the slices (not `@{$r}[...]`, a subscript
after braces, which stays cut), and of the seventh's every form but
the default before an operator: `say for @a`, `map { ucfirst lc }`,
`grep { length }`, `map EXPR, LIST`, a pattern alone. The programs
keep what was written; each bend is the record of what the language
was when it was met. Some later rows were loosened before it, by
other decisions: `int` and `abs` (step 22a), `scalar` without brackets,
`... or die` and `... or return`, `sort(LIST)` (D262) and D150's
newline in a `sprintf` or a join.

Of the 54 programs, 11 needed no bend at all: factorial, fibonacci,
even-odd, bottles, ackermann, hanoi, collatz, binomial, sieve, tree and
iterators (numbers, recursion, arrays, closures). Every program that
reads text needed one, nearly all of them `split`.

Two further kinds of bend are the tests', not the language's (at the
end): the oracle check's reading rule for a hash's order made 14
programs sort keys whose order nothing could see, and one program was
cut to a smaller game tree for the test knobs.

## What the language caught

Three times the language stopped a program of the author's that perl
would have run on, and each time the program was wrong:

- **evaluator**: `my $p = $prec{$op};` for an operator the table did
  not have, then `$p + 1`. perl warns `Use of uninitialized value $p`
  and prints a wrong bracketing; the language faults `undef where a
  number is wanted` (D48). Written `$prec{$op} // 4`.
- **roman**: `$v < $next` where `$next` was `$value{$chars[$i + 1]}`
  of a character that is not a Roman digit. perl warns and goes on
  (E24-undef-compare); the language faults (D48). Written `($value{...}
  // 0)`.
- **rational**: an approximation of e as an exact fraction, to 15
  terms. The products pass 2^63, and perl goes on in doubles and prints
  `1.33897666568107e+16/4925819875123623` as a fraction, in silence
  (E24-rational-overflow); the language faults `modulus of a number
  outside the integers` (D35). Cut to 12 terms, where both are exact.

And the freeze (D17) faulted an insertion sort written over `1 ..
$#a` while it moved the elements of `@a`; perl does what was meant
there (E24-insertion), so that one is a bend, above.

## By decision

Each entry: the Perl, what the compiler said, what was written, and a
judgement.

### D108: a dereference without braces

28 programs, about 89 places: `@$cols`, `$#$m`, `%$data`, `@$x[$i ..
$#$x]`, `@{ $grid[$i] }[0 .. 2]`. Refused, `@$ before a name is cut
(D108): an array through a reference is written $r->@* or @{ $r }`;
written `$cols->@*`, `$m->$#*`, `$data->%*`, `$x->@[$i .. $x->$#*]`,
`$grid[$i]->@[0 .. 2]`. perl reads them as the arrow (E24-deref-bare).

Every one is mechanical, and a script did most of them. The cost is
in reading old code, not in writing new: a programmer who writes
modern Perl writes the arrow already (Chalk's own style rule). The
slice through braces, `@{$r}[...]`, is the one a programmer will get
wrong twice: the first rewrite, `$r->@*[...]`, is refused too (`a
subscript after ->@*`), and the right one is `$r->@[...]`.

### Not yet: `split`, regexes (steps 19, 20)

19 programs, 26 places: `split //, $s` (11), `split /,/` and `split
/\./` (5), `split /\n/` (3), `split " "` and `split / +/` (3), and
`=~` with a pattern (7: digits, letters, blanks, an assembler's line).
Refused, `expected a value, found 'split'` or `'=~' is not in the
language yet`. Written as helpers: `chars($s)` (`map { substr($s, $_,
1) } 0 .. length($s) - 1`), `words($s)` (13 lines), `lines($s)` (9,
with `index`), `index` and two `substr` for one comma, and `ge`/`le`
comparisons for a character class (`$c ge "0" && $c le "9"`). The
assembler in stackvm took about 35 lines for the four a regex had.

This is the largest cost in the set, and the one every reader will
feel: no program that reads text is written as a Perl programmer would
write it. A `split` on a literal (`//`, `' '`, `/,/`, `/\n/`) needs no
regex engine and would remove most of it; but perl's `split` always
takes a pattern (`split /./` is every character a separator,
E24-split-dot), so even that is a proposal with a list of what counts
as a literal.

**Taken in since**: `=~` at step 19, `split` at step 20b (D356,
D357), and `s///` at step 20c (D352 to D355): every form these programs met is in, `split //`, `split /,/`,
`split /\./`, `split /\n/`, `split " "` and `split / +/`, and a string
like `"."` that perl reads as a pattern is refused by name. The helpers
are left as they were written, a record of what the bend cost; a program
written now uses `split`.

### Not yet: `int` and `abs` (step 22)

11 programs refused (`expected a value, found 'int'`), 21 places, and
in 5 more the author wrote round it before compiling. `int($n / 10)`
became `($n - $n % 10) / 10`, `int(($lo + $hi) / 2)` became `($lo + $hi
- ($lo + $hi) % 2) / 2`, `3 * int($row / 3)` became `$row - $row %
3`, and two programs (numwords, calendar, which is Zeller's congruence
and is nothing but `int`) defined `sub idiv ($n, $d) { ($n - $n % $d) /
$d }`, which is right only for non-negative operands. `abs($c - $col)`
became `$c > $col ? $c - $col : $col - $c`.

`int` and `abs` wait for step 22 with the clock and the random
numbers, and need nothing of either. They are the commonest builtins a
program about numbers wants. One relief found by the way: `" " x 2.5`
and `$a[2.0]` are in, cut toward zero as perl cuts them, so a half
that is only used as a count or an index needs no `int`.

### Step 9's rule: `scalar` takes brackets

11 programs, 17 places: `scalar @solutions` in a `printf`'s list,
`scalar @items` in a closure's return, `scalar keys %count`, `scalar
@{ $d{$_} }`, `identity(scalar @$m)`. Refused, `scalar needs brackets:
scalar(@a)`; written `scalar(@solutions)`. And `scalar(grep { ... }
...)`, refused `scalar names an array, found 'grep'`; written `my
$leaps = grep { ... } ...;`, a count where one value is wanted (D84).

No decision is behind it: step 9's design says "`scalar(@a)`, of an
array and nothing else", and the census lists `scalar` without
brackets among its open refusals. perl's `scalar` is a named unary
operator, as `length` is (E24-scalar: `scalar @a + 1` is the count plus
one, and `scalar @a == 3` compares the count). Of all the refusals met
here this is the one with the least reason and the most bites.

### D20: `eval`

5 programs: `eval { ... }; print "...: $@" if $@;`. Refused at the
`$@` in a string (`'$' in a double-quoted string begins a variable, and
no name is hard against it`), which is the right refusal at the wrong
place. Written `try { ... } catch ($e) { print "...: $e"; }`, which is
better Perl and perl's own since 5.40. Not resented by anyone who has
written `try`.

### D55: `$a` and `$b`

`sub gcd ($a, $b)` (Opal's own gcd, refused), `my $a = [[1, 2, 3],
...]` for two matrices, `for my $b (sort { $a <=> $b } keys %bins)`.
Refused, `$a is not a name a program may declare: $a and $b are the
two values a sort gives its block`. Written `$a1`, `$ma`, `$bin`; and
in bank, bignum and stackvm the author wrote `$a1` before the compiler
could say so. perl takes Opal's gcd in silence (E24-a-param). Resented
a little: `($a, $b)` is the natural pair of parameters, and a program
that sorts nothing gains nothing from the rule.

### D85: `$_` is written

`say for @log;` (two programs), `map { ucfirst lc } words($s)`, `grep
{ length } split / +/, $s`. Refused, `expected a value, found 'for'`
and `lc needs an argument`. Written `say $_ for @log;`, `map { ucfirst
lc $_ }`. perl prints what was meant (E24-say-for, E24-ucfirst-lc).
The message for `say for` does not say what is missing.

### D56, D146: a statement joined by `or`

`my $f = $ops{$op} or die "unknown operator $op\n";`, `my $action =
$turnstile{$state}{$event} or die "...";`, and `my $node =
$list->{head} or return undef;`. Refused, `'or die' after a statement:
a statement is not joined by a word operator here (D56); write die ...
unless ...;` and `return is a statement, not a value`. Written as two
statements, `my $f = $ops{$op}; die "..." unless defined $f;`.

perl's meaning is plain (E24-or-die, E24-or-return): the assignment,
then `die` if it gave something false. D146 kept the door open: "with
files, step 21 may want it". This is the one a Perl programmer will
meet in the first file they open, and resent.

### D17 and D81: places that don't flow

- luhn: `for my $d (reverse split //, $digits) { $d *= 2 if ...; }`:
  the loop variable is read-only (`$d is its loop's variable, and
  read-only`); a `my` copy inside the loop. perl changes the list's own
  element (E24-loop-variable), which here was a temporary.
- luhn, maze: `substr($typo, $pos, 1) = $d;`. Refused, `the left side of
  '=' is a variable, an element, an array, a hash, or a list of them in
  brackets`; written `substr($good, 0, $pos) . $d . substr($good, $pos +
  1)` (E24-lvalue-substr).
- sorting: an insertion sort, `for my $i (1 .. $#a) { ... $a[$j + 1] =
  $a[$j]; ... }`, faults `an array was changed while a foreach is over
  it`: `$#a` names `@a` (D81). Written `my $last = $#a; for my $i (1 ..
  $last)`. perl sorts (E24-insertion). The fault is the language working
  as designed, and the message does not say that `$#a` was the culprit;
  the first reading is "but I'm not looping over `@a`".

### D150: a `die` over two lines

`die sprintf("%s has %d, can't take %d\n", ...)` with its `if` on the
next line, and `die "cycle among: " . join(" ", ...) . "\n"` likewise.
Refused, `a die in a statement, a test or a header over more than one
line: perl names a line of its own choosing there, ...; put it on one
line, or end the message in a newline`. Both messages do end in a
newline, and perl adds no line to either (E24-die-sprintf,
E24-die-concat); the rule looks only for a last argument that is a
string literal ending in one. Written with the condition taken into a
`my` first, so the `die` fits a line. Resented, because the message
the compiler asks for is the message that was written.

### D80, T154: a string as the end of a range

- bases: `my @digits = (0 .. 9, 'a' .. 'z');` faults `a string as the
  end of a range`; written `(0 .. 9, map { chr(ord('a') + $_) } 0 ..
  25)`. String ranges are string increment, which is cut (D52).
- dynprog: `my ($amount, @coins) = @$case;` with `$case = [qw(7 2 4)]`,
  then `for my $x (1 .. $amount)`, faults the same way. perl counts
  `1 .. "7"` as numbers, since both ends look like numbers
  (E24-range-numeric-string, T154). Written with numbers. This one is a
  fault where perl's meaning is the numeric one the language already
  has, met by a value that came from `qw`.

### D78: a list assignment is a statement

`my $count = () = permutations(1 .. $n);` (refused, `an assignment of a
list is a statement`) and `scalar(() = grep { $_ eq "0" } split //,
$f)`. Written `my @all = permutations(...); my $count = @all;`. The
countof idiom is rare and ugly; not resented.

### D114 and T249: the store makes what the right side read

matrix's transpose, `$t[$j][$i] = $m->[$i][$j];`, where `@t` is
returned as `\@t`. Refused, `the store makes what it goes through,
which the right side has already taken: perl takes it after it is
made; take the value into a my first`. Written `my $v =
$m->[$i][$j]; $t[$j][$i] = $v;`.

The rule is sound: with `my @t = (undef)` and `$m = [\@t]`, perl
stores the new row in itself (E24-transpose-alias). But it needs the
element read on the right to exist already and be the very slot made
on the left, which no transpose does, and the compiler cannot see that
`$m` is not `\@t` because `@t` has its reference taken. Resented: this
is the textbook code, and the message is hard to act on without
knowing T249.

### D76 and D163: the memoiser

`return $cache{$key} //= $f->(@args);`, in a memoiser whose `$f` is a
code reference. Refused, `a later part of '//=' can change %cache,
which an earlier part names: perl reads it after the change; take the
value into a my first`: a call through a reference may be any sub with
no name in the program, and one of them is the memoised closure,
which stores into `%cache`. Written as four lines, `return $cache{$key}
if exists $cache{$key}; my $v = $f->(@args); $cache{$key} = $v; return
$v;`. perl prints the same either way here (E24-memo). Resented a
little: it is the idiom, and the refusal is right in general.

### The rest, one each

- **D22**, memoize: `join($;, @args)`, refused at the `$;`; written
  `join(",", @args)` (E24-subsep).
- **D15**, statemachine: `$buf = $c, return 'number' if $k eq
  'digit';`, three times. Refused, `a comma after an assignment's right
  side: perl takes the assignment for the first item of a list; put the
  list in brackets`; written `if ($k eq 'digit') { $buf = $c; return
  'number' }`. perl runs it (E24-comma-return). Clever code, and no
  loss.
- **D84**, strings: `$clean eq reverse $clean`. Refused, `reverse where
  one value is wanted: perl joins its arguments and reverses the
  characters there, which is another function`; written `join("",
  reverse chars($clean))` (E24-reverse-scalar; 16d may bring it).
- **D89**, anagrams: `join "", sort(letters($w))`. Refused, `sort takes
  no brackets of its own`. Without the brackets perl takes `letters`
  for the comparator and sorts the one string it returns
  (E24-sort-name), so the brackets are what a Perl programmer writes.
  Written `sort { $a cmp $b } letters($w)`.
- **D124**, spiral: `printf "%4s" . "%4d" x 9 . "\n", "x", 1 .. 9;`.
  Refused, `printf's format is a string literal with no variable in
  it`; the format has no variable, but is not one literal. Written
  `say sprintf("%4s", "x"), map { sprintf "%4d", $_ } 1 .. 9;`
  (E24-printf-concat).
- **D91**, calendar: `"$month_names[$m - 1] $y"`. Refused, `in a string
  an index is a whole number or a scalar variable (D91): take the index
  into a my first`; written `$month_names[$m - 1] . " $y"`
  (E24-interp-index).
- **D58**, toposort: `return $level{$n} //= do { ...; $max + 1 };`.
  Refused, `expected a value, found 'do'`; written out as a test, the
  work and a store (E24-do-block).

## The tests' own bends

- **The oracle's reading rule** (`t/checks.py`, `hash_order_shown`)
  rejects a test where a hash's order could show, by pattern, and errs
  toward rejecting. 14 programs met it where no order could show:
  summing `values %h`, building one hash from `keys` of another,
  `keys %h` handed to a function that makes a set, a hash's truth
  (`unless %$data`), a hash handed to a sub through a code reference,
  and **`my (%start, %end);`**, a declaration of two hashes in one
  `my`, read as "a whole hash without sort". Each was given a `sort`
  it does not need, or split into one `my` per hash. The declaration
  is a false alarm of the rule that a fixture could pin; the rest are
  the price of reading by pattern, and were cheap.
- **The knobs**: tictactoe's first draft played from an empty board,
  549,946 positions; under poison (a collected string's memory is never
  used again, and the cap counts it) it ran out of its 256 MB, and
  without the knobs took four seconds. The game now starts two moves
  in. Not a difference from perl, but a measure: a program the size of
  a small game tree is too big for a golden test as the tests run.

## Five refusals to loosen

In order of how much they would give back, each with what perl does.

1. **`scalar` without brackets** (step 9's rule; 11 programs). perl's
   `scalar` is a named unary operator: `scalar @a`, `scalar keys %h`,
   `scalar @a + 1` (the count plus one), `scalar @a == 3`, and
   `scalar(grep { ... } @a)` are each what they look like
   (E24-scalar). Take it in with `length`'s rules (D41) and `keys`'s
   (T220), and `scalar` of a `grep` or `map` as its count (D84).
2. **`EXPR or die LIST;`, `EXPR or return ...;`, `or next`, `or last`**
   (D56, D146; 3 programs here, and every program that opens a file).
   perl assigns, then dies if the value was false (E24-or-die,
   E24-or-return). A statement that is an assignment or a call, then
   `or` and one of those four, is a second spelling of `unless` and
   changes no meaning the language has.
3. **`sort(LIST)` with the bracket hard against `sort`** (D89; met once
   here, and `sort(keys %h)` is in the Status's list of what a Perl
   programmer writes). perl is silent for it (E24-sort-brackets) and
   warns only with a blank between (`sort (...) interpreted as
   function`, E24-sort-blank, T190), which can stay refused.
4. **A message that ends in a newline inside `sprintf` or at the end of
   a join** (D150; 2 programs). perl adds no line when the string it
   is handed ends in a newline (E24-die-sprintf, E24-die-concat): the
   compiler can see it when the last piece of a concatenation is a
   literal ending in one, or a `sprintf`'s literal format ends in one.
5. **The store that makes what the right side read** (D114, T249; the
   transpose). perl makes the hop after it has taken the right side,
   which differs only when the element read on the right exists and is
   the slot the hop makes (E24-transpose-alias; when it does not exist
   perl stores undef, as the language would, E24-transpose). A check
   as the store runs, faulting in that one case, would take the
   textbook code in, in exchange for a runtime test the refusal does
   not need.

And two that are not refusals by decision, but the largest costs in
the set, to pull forward from their steps if they can come alone:
**`int` and `abs`** from step 22 (16 programs; they need nothing of
the clock), and **`split` on a literal** from step 20 (19 programs met
`split` or a regex; perl's `split` always takes a pattern, so the
literal forms would need a list, E24-split, E24-split-dot). Next after
those: a numeric string as the end of a range (T154: perl counts `1 ..
"7"` as numbers), and `$a`/`$b` as parameters of a sub that sorts
nothing.

## grey-static: three ports

`examples/grey-functional.pl`, `grey-stream.pl` and `grey-util.pl`
(2026-11-29): 36 modules of `stevan/grey-static` at a2f7ad5, the seven
of `functional/`, 27 of the 30 of `stream/` (Throttle, Debounce and
Timeout want the concurrency classes, which wait for step 29) and
`Option` and `Result` of `datatypes/util/`, with their tests,
`t/grey/static/01-functional/` (13 files), `02-stream/` (15 of 16; the
16th is the three left out) and `05-datatypes/300-util/` (2), each
`eq_or_diff` and `is` turned into a line printed. Every program prints
what perl prints, and what perl prints is what the tests' own
`@expected` say. The classes are grey-static's text but for the bends,
each marked `bend:` where it is; `grey-stream.pl`'s classes were cut from
grey-static's files by a script that asserted each bend matched once.

This is a different measure from the 54 above: a codebase in modern
Perl (`class`, signatures, `->@*` nearly everywhere, no `@_` in what
was ported) written by someone who had not read the Status. Compiled, it met
very little of what the 54 met, and one thing they never did: classes
with class methods, which D323 then took into the language (below).

| What | Decision | Places | Resented? |
|---|---|---|---|
| a sub in a class, called as a class method: `Stream->of(...)`, `Comparator->numeric`, `Stream::Collectors->ToList`, `Error->throw(...)` | D171, until D323 | was 9 subs, and the throw at 13 places | was **yes, most of all**, and is gone: D323 (2026-11-29) takes class methods in, and the ports call each as grey-static wrote it. What is left of it: `package Stream::Collectors` is a class; grey::static::error's `Error`, not ported, is a class of the port's own with `throw`; Comparator's two singletons are variables of the file, for want of `state` |
| `$finisher ? $finisher->(@acc) : @acc` taken where one value is wanted; `wantarray` | D18 | 1, met by 5 calls; 1 | yes: a fault at run time where perl picks the branch, and the class has to be read to see why |
| `use overload '""'` | overloading, Cut with no decision of its own | 2 | a little here (`->to_string` is written); more in the collections, all five of which have it |
| `state` | D160 | 2 in a class, 6 in the tests | a little: a variable the closure sees does it |
| `my sub` | D160 | 1 in a class (a `my method`), 3 in the tests | no: `my method` is the better word in a class |
| `die` over two lines, with no newline at the end of its message | D150 | 3 | a little |
| `->can('apply')` as a test of what an object is | T416 | 2 | no: `isa` says it |
| `X or return false if ...;` | D260 | 1 | a little |
| `map EXPR, LIST` | D85 | 1 | no |
| `$stream_class->new(...)`: a class named by a value | D173 | 1 method left out (`flat_map_as`) | not here: nothing ported calls it |
| the tests: `'a' .. 'e'`; `sub ($a, $b)`; `$_[0]`; `sub open`; a class declared inside a subtest | D80 and T154; D55; D17; D21 and T28; step 17a | 3; 1; 2; 2; 1 | little: each is what the tests wrote, not the classes |
| `use`, `package`, `export_lexically`: the loader | step 18 | every file | not yet a bend: one file, so the `use` lines go; `Some`, `None`, `Ok` and `Error` are subs of the program |

What perl does with each is a row of `docs/briefs/claims24.py`,
`E24-gs-...`. The rows under them:

- **D171, and then D323** (E24-gs-class-method, E24-gs-class-state;
  claims17.py, `D323-...`). perl calls `S->of(3)` with `S` first, and
  `$class->new` makes an `S`; a `state` in such a sub is one value for
  the run. First written: the constructors as subs of the program
  (`stream_of(...)` in 81 calls), `ToList()` and `JoinWith($sep)` as subs,
  and each `Error->throw(...)` as a `die`. A Perl `class` has `new` and
  nothing else to make an object with, so a class method is how such
  code spells a second constructor: of the 48 files of these three
  directories, 12 have one. Stevan asked for class methods the same
  day, and D323 took them in, reviewed first (TRAPS T785 to T790); the
  three programs were then written again with them, and print what they
  printed. What D323 does not give: `state` (Comparator's singletons
  are variables of the file, set the first time), and `package`, so
  `Stream::Collectors` is a class whose two subs are class methods.
- **D18** (E24-gs-ternary-list, E24-gs-wantarray). `method result {
  $finisher ? $finisher->(@acc) : @acc }`: in perl a scalar caller gets
  the joined string from a collector with a finisher, and the count
  from one without. The language faults `returned a list where one
  value is wanted` for both, at run time. The count is the trap, and
  the fault is right to stop it; the string is the cost, and 012's five
  `JoinWith` tests are written `my ($result) = ...`. `Stream`'s
  `return wantarray ? @result : $result[0]` is `return @result`: a
  terminal with an `on_close` hook, called where one value is wanted,
  faults; no test does that.
- **Overloading** (E24-gs-overload). `use overload '""' => \&to_string`
  in `Option` and `Result`: perl prints `Some(1)` for the object. Left
  out, and `->to_string` written where the program prints one. Step
  17's text took overloading up and cut it; it has no decision, and the
  plan's survey (2026-11-26) counted seven modules that want `""`
  alone.
- **D160** (E24-gs-state-supplier, E24-gs-my-sub). `sub { state $i =
  10; $i++ }` is a `my $i = 10;` before the closure; `my sub capture`,
  passed as `\&capture`, a code reference in a `my`; `my sub execute
  ($self, $terminal)` inside `class Stream` a `my method execute
  ($terminal)`, called `$self->&execute(...)`.
- **D150** (E24-gs-die-two-lines). `Stream::Match::Builder`'s three
  `die "Cannot call ..."` with the `if` on the next line; perl names the
  line of the `die` here. Joined to one line each.
- **T416** (E24-gs-can). `FromIterator` checks `blessed($next) &&
  $next->can('apply')`; written `$next isa Function`, which is what it
  meant.
- **D260** (E24-gs-or-return-if). `FlatMap`'s `$self->_populate_current
  or return false if not defined $current;`, written as an `if` around
  `return false unless ...`.
- **D85** (E24-gs-map-expr), `map $_->source, @sources` in `concat`,
  written `map { $_->source } @sources`; **D173**
  (E24-gs-class-by-value), `flat_map_as($stream_class, $f)`, left out;
  **D21, T28** (E24-gs-sub-open), the tests' `sub open` and `sub close`;
  **step 17a** (E24-gs-class-in-sub), a class declared in a subtest's
  sub; **D17** (E24-gs-underscore), `sub { $_[0] + 1 }`; **step 18**
  (E24-gs-export-lexically), the four constructors the loader exports.

**The tests' own bend.** The oracle's reading rule (`hash_order_shown`,
above) reads `Stream::Match->new( %opts )` and `$self->build_matcher(
%opts )`, a hash passed whole as named arguments, as an order shown,
though a name can't be in a hash twice; the four places pass `map { ($_
=> $opts{$_}) } sort keys %opts`.

**What the language caught**: nothing. No program needed a change for a
fault the code deserved; every fault met (D18's, above, and D80's for
`'a' .. 'e'`) was at code that is right under perl.

**What the port found in grey-static**, which perl agrees with and the
language does too, since it prints what perl prints:

- `Option::or_else` is `Option->new(some => $some) // ...`, and an
  object is always defined, so `None()->or_else(Some(5))` is `None()`
  (E24-gs-or-else-none; `grey-util.pl` prints it). The test checks
  `or_else` on a `Some` only.
- `stream.pm`'s POD says `Stream->iterate(1, sub ($x) { $x + 1
  })->take(5)` prints 1 to 5. It prints 2 to 6: the seed is not
  given, as `014-sources.t` says ("iterate does not include the seed
  value") and `grey-stream.pl` shows.

## grey-static's numeric classes

`examples/grey-tensor.pl`, `grey-vector.pl` and `grey-matrix.pl`
(2026-11-29): `stevan/grey-static`'s `datatypes/numeric/` at a2f7ad5,
Tensor, Scalar, Vector, Matrix and `Tensor::Ops`, the same classes in
each, with the tests of `t/grey/static/05-datatypes/` split three ways:
`000-tensor` and `010-core` (812 checks), `100-vector` (497) and
`200-matrix` (1,033). The tests are 6,489 lines of `Test::More`, too
many to write out by hand as the streams' were: a script
(`docs/briefs/grey-numeric-tests.py`) turns each `subtest`,
`throws_ok`, `like` and `$_[N]` into the language, mechanically, and a
`Test::More` of the program's own prints what each check saw. Every
check prints what it prints under perl; perl's run is the expected
output. Ported after D323, so every class method (`Tensor->initialize`,
`->construct`, `->ones`, `Matrix->eye`, `Vector->concat`,
`Scalar->initialize` and the rest, 14) is as written; before it, a
measure of the same port found D171 its largest cost, since these
constructors are inherited, and `Matrix->ones` makes a Matrix only
because a parent's class method calls `$class->initialize`.

| What | Decision | Places | Resented? |
|---|---|---|---|
| `use overload`: `+ - * / % ** ! == != < <= > >= <=> neg ""` on Tensor, `0+` and `bool` on Scalar | overloading, Cut with no decision of its own | 2 classes; 31 subtests and all of `010-core/001-scalar.t` that test them, left out | yes, for this code: a numeric class is what overloading is for. The methods (`add`, `mul`, `eq`, ...) say each operator, and the tests mostly call those; 17 subtests are named for an operator, 14 more use one (11 found by reading, 3 by perl, where each dies with an object's address for a class's name) |
| `my sub` in a class | D160 | 4 | a little: subs of the program, called `main::tensor_...(...)` in the class (D178) |
| `package Tensor::Ops { sub add ... }`, passed as `\&Tensor::Ops::add` | step 18 | 28 subs, 32 references and a call | a little: `sub ops_add` and `\&main::ops_add` |
| `List::Util`'s `reduce`; POSIX's `floor` and `ceil` | step 18; 22d | 3; 2 | a little: loops, and `int` |
| `@$data`, `@$shape` | D108 | 30 | no: mechanical, and not marked one by one |
| `die` over two lines with no newline at the end of its message | D150 | 4 | a little |
| `sub concat ($class, $a, $b)` | D55 | 3 | a little |
| `Tensor::binary_op($self, $f, $other)`: a parent's method called as a sub | T411 | 1 | no: `$self->SUPER::binary_op(...)` says it |
| `return $self->slice_data_array($i) if ...` where one value is wanted (`shift_horz`) | D18 | 1 | a little: perl gives the slice's last value; `(...)[0]` |
| `map { $f->($_) } @$data` where `$f` is any code reference | D77, D163 | 1 | a little: the closed world sees a test's closure that changes the array; the elements are taken into a `my` first |
| `map { (0) x ($_ - 1), 1, ... }` | D113 | 1 | no |
| `╭─`, `╰─` printed by `to_string` | D39 | 1 | no: `use open ':std', ':encoding(UTF-8)';`, where perl warns "Wide character" |
| the tests: `sub { $_[0] * 2 }`; `throws_ok { ... } qr/.../`, `like($e, qr/.../)`; `Test::More`, `Test::Exception` | D17; step 20; step 18 | 89; 28; every file | little: a signature; the message printed instead of matched; a `Test::More` of the program's |

**What the port found in grey-static**, which perl agrees with:

- `at` checks only the flat index, so on a 2×2 tensor `at(0, 2)` is the
  element at `(1, 0)`. The tests expect an error there
  (`010-access.t`, `210-access.t`), and both fail under perl: the two
  `not ok` lines in the expected outputs are grey-static's, and run
  against grey-static's own loader `Tensor->initialize([2, 2], [1, 2, 3,
  4])->at(0, 2)` is 3.
- `construct` for three dimensions and more gives each element the
  coordinates `int($i / $stride)` over the reversed strides, with no
  modulus: element 5 of a 2×2×2 is handed `(5, 2, 1)`, not `(1, 0, 1)`.
  No test reaches it.
- `Matrix->concat` and `->stack` name the first matrix's rows (or
  columns) twice in their message: `Rows must be equal to concat (2) !=
  (2)`.

## grey-static's concurrency

`examples/grey-executor.pl`, `grey-flow.pl` and `grey-flow-more.pl`
(2026-11-30): `stevan/grey-static`'s `concurrency/util/` (Executor,
ScheduledExecutor, Promise) and `concurrency/reactive/` (Flow: its
publishers, subscribers, subscriptions and operations), 16 modules, the
same classes in each, with the 25 test files of
`t/grey/static/04-concurrency/` that are theirs, split three ways (170,
121 and 158 checks), turned by `docs/briefs/grey-concurrency-tests.py`
as the numeric tests were. Every check prints what it prints under perl.

grey-static's concurrency is a loop of callbacks in plain Perl, an
executor's queue run a tick at a time, with no thread and no
input or output, so nothing of the runtime's own is needed for it;
step 29, which is to give the runtime concurrency, has it as input. One
thing in it reads the outside world: ScheduledExecutor's clock, which is
`Time::HiRes`'s monotonic one, and its `wait`, which sleeps. Its bend is
the largest here and the one that makes the programs possible: a clock
of the executor's own, which `wait` moves on. perl and the language then
run the same simulated time, and every timer fires in the same order in
both; with the real clock no test of it could print the same thing twice.

The actors (`concurrency/actor/`, 27 modules, 10 test files) are not
ported, and wait for step 29 (Stevan, 2026-11-30). They are made of three
things the language refuses by design, not for want of a step: a
handler declared by an attribute, `method on_ping :Receive(Ping)`, whose
`MODIFY_CODE_ATTRIBUTES` fills a registry as perl compiles (attributes
but the class ones are Cut, and the registry is a `my` in a class's
block, D171); a handler called through a value, `$actor->$coderef(...)`
(Later); and an actor made from a class's name a field holds,
`Actor::Props->new(class => 'MyActor')` and then `$class->new(%$args)`
(D173). Porting them is rewriting how every actor is written.

| What | Decision | Places | Resented? |
|---|---|---|---|
| `Time::HiRes`: the monotonic clock and `sleep` | 22d; and a test can't show real time | ScheduledExecutor's `now` and `wait` | not here: a simulation is what a test wants. It shows in two checks, `not ok` under perl too: grey-static rounds a timer's end down to the millisecond, `int($t * 1000) * 0.001`, and an exact clock reaches 14.999 ms where a real one is always a little late |
| `use constant` in a class | step 18 | 5 (Promise's three states, ScheduledExecutor's two precisions) | a little: the precisions are written out; Promise's states are class methods (D323), as the tests call `Promise->IN_PROGRESS` |
| `my sub wrap` in a class | D160 | 1 | a little: a sub of the program, as perl's sees no field |
| `$self->new(...)` | D173 | 2 | no: `__CLASS__->new(...)` |
| a parameter with a field's name, `sub ($error)`, `method unsubscribe ($downstream)` | D178, T430 | 2 | no, and the first is a real hazard: perl hides the field in silence |
| `eval { }` and `$@`; `@_` | D20; D17 | 1 and 3 in the tests; 1 | no |
| `split '::' => __CLASS__` for the last part of a class's name | step 20 | 3, in debugging strings no test prints | no: a match's capture |
| `@$sources`, `@$args` | D108 | 9, and 8 in the tests | no |
| the tests: a class in a `package` block; `sub ping` and `sub pong` in a file that is a block here; `sub ($a, $b)`; `{ value => $x }` as a sub's value; `map { refaddr($_) => 1 }` | step 18 and 17a; step 8; D55; D113; D113 | 4; 2; 4; 3; 1 | little |
| the tests: one reads the real clock (`Time::HiRes::sleep`); one catches the die of a `new` not given a required parameter, which is a fault here, and a fault is not caught (D178, D13) | 22d; D178 | 2 subtests, left out | no |

**Changed, not bent** (2026-11-30): four changes to ScheduledExecutor's
timers, each marked `change:` in the code, which perl runs as it runs
grey-static's text and which print the same. Stevan asked for the second,
after the benchmarks (D325) named it; the others are the builder's.

- **The hang**: `should_wait` made any wait under a millisecond 0, and
  `1.025 - 1.024` is `0.000999...`, so with two timers a millisecond
  apart the simulated clock could stop just short of the second, which
  then never fired: the run loop turned for ever, under perl as here.
  With grey-static's real clock it is a spin of under a millisecond.
  Now only a wait of 0 or less is 0.
- **`_get_next_timer`** grepped every timer each time it was called, and
  the run loop calls it once for each timer that fires: a count of the
  timers not cancelled says the same.
- **`cancel_scheduled`** looked for its timer through all of them: a hash
  from id to timer.
- **`schedule_delayed`** sorted every timer again for one that came out
  of order: it halves its way to the place the stable sort put it.

With 4,000 promises a millisecond apart, half under a timeout that is
cancelled, perl took 4.7 seconds with the hang alone fixed and 0.13 with
all four; 16,000 took 1.1 seconds, where the hash alone left 44. The port's
own test at the end of `grey-executor.pl` hangs on the old class.

**What the port found besides**: `refaddr`, which `SURFACE.md` had had
In since step 17, had never been built, and was refused wherever it was
written; grey-static's Executor tells its executors apart by it. Built
at D324, and these programs use it as grey-static wrote it.

## Not on this machine

The table's "about 25 small programs" of Crayon's plan (`stevan/p5-Crayon`,
`docs/superpowers/plans/2026-03-31-crayon-interpreter.md`) could not be
read: the repository is not on this machine, and attaching it was
refused. They are described as subs, classes, references and `try`;
the programs here cover the subs, references and `try` of that
description with programs of their own (closures-stack, bank,
linkedlist, tree, pqueue, events, inventory), and the classes wait for
step 17. Opal's (`stevan/pp`) were read: factorial, fibonacci, gcd,
even-odd and bottles are its `tests/`, ported and grown; ackermann,
hanoi, collatz, binomial and sum-digits its `author/TESTING.md`.
