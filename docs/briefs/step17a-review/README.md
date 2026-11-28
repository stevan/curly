# Step 17a, classes: the independent review

2026-11-28, by a reader who did not build the step, on the tree with steps
16d, 19, 21 and 22 merged (2118f18). Asked: find a program the compiler
takes, that runs without a fault, and prints what perl 5.42 does not; and,
of less weight, a program it takes that perl does not compile or warns of.

The method is the one the reviews of 16d, 19 and 21 used: a driver
(`reader/drive.py`, over `reader/both.py`, after step 21b's) that puts
each program beside perl in a directory of its own, with a collection at
every allocation and poison, and compares stdout, stderr, the exit status
and the files left; and families of programs, by hand and from
generators, each family a file of `reader/`. A verdict a program: `same`,
`fault` (a fault, nothing printed before it that perl did not print),
`refused`, `WRONG`.

**18,548 programs; seven findings, T730 to T736, each mended; no WRONG
on the tree as it is left.** Four of the seven are step 17a's. Three are
older, met from inside a class and no more a class's than a sub's: the
items of `[ ]` and `{ }` (step 13a), `substr` among arguments (step 8),
and a brace perl guesses at (step 13a). Two of those printed what perl
does not from programs with no class in them, and had stood through every
review and the fuzzer.

## What was attacked, and the tallies

On the final tree (the findings' own programs are refused or fault
there; the counts of the first runs are in each finding).

| File | What | Programs | same | fault | refused | WRONG |
|---|---|---|---|---|---|---|
| `cases1.py` | construction | 62 | 34 | 17 | 11 | 0 |
| `cases2.py` | `isa`, calls and arrows beside every operator | 2,757 | 686 | 381 | 1,690 | 0 |
| `cases3.py` | a read before a change, through every way of changing | 1,862 | 585 | 143 | 1,134 | 0 |
| `cases4.py` | fields in every form; handles in fields | 142 | 80 | 15 | 47 | 0 |
| `cases5.py` | objects as values; inheritance; the invocant | 403 | 59 | 258 | 86 | 0 |
| `cases6.py` | taken and not Perl: attributes, heads, names | 1,067 | 193 | 139 | 735 | 0 |
| `cases7.py` | the collector, depth, cycles, handles | 290 | 221 | 9 | 60 | 0 |
| `cases8.py` | scopes, the words of the feature, lines, arguments of `new` | 490 | 272 | 21 | 197 | 0 |
| `gen9.py` | the generator, seeds 1 to 50 | 5,000 | 1,798 | 185 | 3,017 | 0 |
| `cases10.py` | names, `$_`, builtins, what a method gives | 1,630 | 1,019 | 200 | 411 | 0 |
| `cases11.py` | a brace where a value may begin | 4,845 | 2,822 | 398 | 1,625 | 0 |
| | all | 18,548 | 7,769 | 1,766 | 9,013 | 0 |

(Two programs of cases7 more are counted as faults after a difference:
a default and an `ADJUST` that make their own class without end, where
perl 5.42 dies of a segmentation fault with nothing printed, T440, and
the language prints what came before and faults `recursion too deep`.)

By hand beside them, about 260 programs more (`reader/hand.txt`, run
by `reader/quick.py`: the probes each finding was narrowed with; and
the questions put to perl alone: which lists make
`substr` a place, what an empty method gives in each context, where a
brace is guessed).

- **cases1**, construction: the order of `new`'s arguments, the fields'
  defaults and `ADJUST` (T400, T427) with arguments that print, change
  what a later default reads, or die; defaults that read fields above
  and below, `__CLASS__`, make another object of the class; `//=` and
  `||=` against undef, false and absent; an odd count, an unknown name,
  a name twice, undef and a reference for a name, and which fault comes
  first; a hash, an array and a call spread into the arguments; a class
  used above its declaration.
- **cases2**, syntax: `isa` on either side of every binary operator and
  after every prefix operator and named unary operator, steps 19's and
  22's among them (1,400 programs); a method call with no brackets hard
  against, and a blank before, every operator and bracket, for methods
  named `x`, `m`, `s` (the lexer's quotes); every way of writing a class's
  name before `->new`, `->m` and `::`; a hundred shapes of call that are
  not in the language.
- **cases3**, D172 in reverse: 98 shapes in which one part reads a
  field, an element of one or a variable and a later part changes it,
  each through 19 ways of changing (a method, with brackets and
  without, a `my method`, a writer, `SUPER::`, a closure kept in a field,
  `new` and `__CLASS__->new` whose `ADJUST` changes the caller, a sub
  handed the object, a reference a method gives back, a reader).
- **cases4**, fields: every form an array, a hash and a scalar take in a
  method (16d's `$#a = N`, `undef`, `substr` of four, `chomp` too),
  closures over fields and `$self`, references to fields, names that
  shadow, and a file handle in a field through `open`, `print`, `<$fh>`,
  `eof`, `close` and step 21b's rules (D276, D279, D287).
- **cases5**, objects as values: an object under every operator and
  builtin of steps 3 to 22 (D112), in every list operator, as a handle,
  a count, a key, a pattern's subject; inheritance, `SUPER::` chains,
  readers and writers over and under methods; the invocant in every
  shape with arguments that replace it (T405, T429).
- **cases6**, taken and not Perl: every spelling and order of the
  attributes of a field, 75 shapes of a field's declaration, 190 heads
  of a class and things in its block, 330 methods (names from perl's
  words and `use v5.42`'s imports, `my method` and `->&` in every
  shape, `__CLASS__`, `$self` assigned, 16d's statements, patterns,
  heredocs and POD in a class).
- **cases7**, the collector: objects made in expressions and held only
  in temporaries across method calls, `new`, defaults and `ADJUST`,
  under a collection at every allocation (T700's watermark), 120 of
  them mixed at random; recursion through methods, defaults and
  `ADJUST` to the limit; cycles of objects, closures and references
  under a cap of 8 MB; handles in fields dropped and written through;
  `<STDIN>` in defaults and arguments; `exit` in a method.
- **cases8**: a field against a file's variable of its name; the words
  of the feature with the pragma and without; a subscript, a call and
  an arrow after a call; 190 places a method's value stands; the line a
  `die` names from a method, a default and an `ADJUST`; 31 ways of
  writing an argument of `new` that is, or is not, the variable itself.
- **gen9.py**, a generator: a method's statement built at random from
  readers (fields, elements, the file's and the method's own
  variables, references) and changers (40 of them), under 40 ways of
  putting two or three together. Most are refused, as they should be;
  the ones taken are held to perl.
- **cases10**: 150 names for a method, a reader, a writer, a `:param`
  and a `my method`; `$_`, `$a`, `$b` as objects; `print`'s guess of a
  handle before an object; the builtins `use v5.42` brings in; what a
  method gives that ends in each of 100 statements that are no
  expression, for a list, for one value and for nothing.
- **cases11** (from what gen9 found): a brace where a value may begin,
  in 57 places, before 84 things that may come first in it.

## What was found

Each is in `docs/TRAPS.md` with perl's answer, in `docs/briefs/claims17.py`
as a statement about perl, a decision (D300 to D304, the reviewer's
defaults, Stevan's to overturn), tests 7000 to 7031
(`reader/tests.py`), and a breakage in `docs/briefs/step17a-mutations.py`
(`"review:"`).

**T730, a `my method` that calls itself** (17a; D300). `class D { my
method down($n) { $n == 0 ? 0 : 1 + $self->&down($n - 1) } method go($n)
{ $self->&down($n) } } say D->new->go(2);` perl: `Undefined subroutine
&D::down called`. The compiler: `2`. perl 5.42 does not see a `my method`
in its own body (a `my sub` it does). Refused, as `->&NAME` above its
declaration was; found by cases6 and cases7.

**T731, an empty method** (17a; D301). `class A { method hook { } } my
@l = $o->hook; say scalar(@l);` perl: `1`, the object, and with
arguments the object and each of them; undef where one value is wanted;
nothing for `method hook() { }`. The compiler: `0`. A fault now where a
list is wanted, raised by the method; for nothing and for one value it
runs as perl has it. Found by cases6.

**T732, a method named `_` or `SIG`** (17a; D300). `class A { method _
{ 1 } } say A->new->_;` perl: `Can't locate object method "_" via
package "A"`. The compiler: `1`. perl keeps both names in `main`,
whatever the package; the builder's list had the file handles' names
and missed these two. Refused, for a reader and a writer too. Found by
cases6 (`_`) and cases10 (`SIG`).

**T733, the items of `[ ]` and `{ }`** (13a; D302). `my $x = 'x'; my $r
= [$x, ($x = 'y')]; say $r->[0];` perl: `y`. The compiler: `x`. D76's
walk had never looked at a new array's or hash's items; a list's it
refused. Refused now, through every kind of call. Found by cases3, 30
programs, each `[$x, CHANGE]->[0]` or `{ p => $x, q => CHANGE }->{p}`.

**T734, `sub A::f`** (8; D300). `class A { } sub A::f() { return 1 }
say 'ok';` perl: `ok`. The compiler wrote C that did not compile, and
stopped with the C compiler's words. Refused. Found by cases6.

**T735, `substr` as a place** (8; D303). `my $v = 'old'; sub ch() { $v
= 'new'; 1 } sub two($p, $q) { "$p$q" } say two(substr($v, 0, 2),
ch());` perl: `ne1`. The compiler: `ol1`. Among a call's arguments, in
the list of a `for`, a `map` or a `grep`, and among `sprintf`'s and
`printf`'s, `substr` of two or three arguments is the piece of the
string itself to perl, read late; `reader/substr-places.pl` asks perl of 55 places, and
prints which. Refused wherever a scalar
variable would be. Found by cases8, as `A->new(got => substr($v, 0))`
read at its field's turn.

**T736, a brace perl guesses at** (13a; D304). `say $h{{ $x => 1
}->{k}};` and `sort(({ $x => 1 }->{k}), 'b')`: perl does not compile
either. The compiler took a new hash. Refused unless perl's guess makes
it one. Found by gen9 (three programs of 2,000), then mapped by cases11:
70 of its 4,845.

## What stood

- **Construction**: T400's two passes, T427's copy at the field's turn
  for every shape of argument but `substr`, the four faults before
  anything runs (D187) and which comes first, `__CLASS__->new` from a
  parent's method, a default and an `ADJUST`.
- **`isa`**: every neighbour, every row; T441 was the last of it.
- **D172, D175, D178**: over 1,800 programs of cases3 and 5,000 of
  gen9 nothing a method, a writer, `SUPER::`, `->&`, a closure in a
  field or a `new` changed was read early, but through `[ ]` and `{ }`.
- **The invocant** read at the call, in every shape; `$self` kept when
  the variable that held the object is assigned in the method.
- **The collector**: no `internal:` and no fault of poison in 290
  programs of cases7 and everything else, all run under the stress
  knob; a `die` out of a method, a default and an `ADJUST` leaves the
  watermark right.
- **D112**: an object is a fault in every operator and builtin tried.
- **The lexer in a class**: `/` after a method's name, methods named
  `m`, `s`, `y`, `q`, `tr`, `x`, heredocs, POD and `__END__`.
- **Readers, writers, signatures, counts**, `SUPER::` from a closure
  and on another object (refused), 400 methods in one class, 300
  parameters, names of 251 characters.

## Usability: loud where perl is fine, and a Perl programmer would meet it

Not mended; the builder's defaults and the decisions stand.

- A `my`, a parameter, a loop's variable or a `catch`'s variable of a
  field's name is refused in the whole class (D178, T430): `for my $x
  (...)` in a class with `field $x`. The commonest refusal met writing
  the cases.
- `$other->&private(...)` on another object of the same class (D178):
  what a `my method` is mostly for in a comparison or a copy.
- A reader of an array or a hash where one value is wanted faults
  (D18, T418): `if ($o->items)`, `my $n = $o->items;`.
- `$class->new`, `ref($self)->new`, `$o->can(...)`, `$o->isa(...)`
  (D173, T416); `scalar($o->list)`.
- A method ending in an `if`, a loop or a `my` has no value (D70), so a
  method written for its effect and called last in another faults
  where the outer one's value is used.
- From this review: `[$x, $self->bump]` and `two(substr($s, 0, 1),
  $o->m)` are refused whenever any method of that name, in any class,
  may change the variable (D172's bluntness, now met in `[ ]`, `{ }`
  and beside `substr` too); an empty `method hook { }` faults where a
  list is wanted.
- perl's own: `Deep recursion` is a warning under a method 100 deep
  without `no warnings 'recursion'` (D67), and perl 5.42 dies of a
  segmentation fault where a default or an `ADJUST` makes its own class
  without end (T440), where the language faults.

## What is doubted

- T735's rule is perl's as 55 probes showed it, not as its source
  says it: another operator that makes `substr` a place may be left
  (`sprintf` was found by chance), and other builtins may be places
  too. `substr` in a plain list is refused where perl would agree.
- D304 takes perl's guess from its lexer as read, with the two tokens
  on one line; `q(k)` and a number with a point are refused there
  without having been asked of perl in every place.
- The families lean on what the reviewer thought of. gen9 is one
  method's one statement; nothing here writes whole programs of several
  classes at random, and step 17a is still not in the fuzzer.
- Nothing was run on a Mac.
