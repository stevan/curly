# Decision log

What was decided, why, and what was turned down, roughly in the order it
came up. **User** means Stevan decided it; **default** means the agent
proposed it and it wasn't explicitly discussed, and is fair to revisit.
D1 to D80 are all Stevan's: D1 to D9 from the first conversation, and
D10 to D32 on 2026-11-24, each either picked from options laid out for
it or accepted as the agent proposed it, which the attribution says.
D33 and D34 were defaults taken at steps 0 and 1, which he confirmed;
D35 to D38 are his answers to step 2's proposal, D39 to D45 to step
3's, D46 to what the review of step 3 left open, D47 to D51 to step
4's, and D52 to D56 to step 5's. D57 was a default the builder of
step 5 took, which he confirmed the same day. D58 to D62 are his
answers to step 6's proposal, D63 to D66 to step 7's, and D67 to D72
to step 8's (D68's number is the builder's default, which he said
to stay with). D73 and D74 were the builder's defaults, from the
review of step 8 and from building it, which he confirmed; D75 is
his, on seeing the build. D76 to D80 are his answers to step 9's
proposal, as its review had amended it. D91 to D94 are his answers
to step 11a's; D95 was the builder's defaults there, which he
confirmed. D96 and D97 are his, on the census; D98 to D101 his answers to
step 12's, D103 his, on the file of differences, D105 his answer on subs with no signature, and D102 the builder's defaults on its review, which he
confirmed. D104 was the builder's defaults from building step 12a,
which he confirmed. D180 to D185 are Stevan's, on the object system
before step 17's proposal, 2026-11-27; D170 to D177 his answers to
step 17's proposal, D178 the builder's defaults on its review, which
he confirmed, and D179 and D187 his, the same day.
What a decision leaves for a step to settle is listed under Open
questions at the end of [`DESIGN.md`](DESIGN.md).

An entry has: a number that's never reused, a one-line title in bold,
the attribution in italics (the person's words quoted where they
matter), the reason, and `Rejected:` with each alternative and why it
lost. A decision that's later changed stays, with a note pointing to the
entry that changed it; the new entry says what it retires.

Sections group entries by subject, not by time. Number by time.

The evidence these lean on is in [`BACKGROUND.md`](BACKGROUND.md), with
paths into the four repositories that were read. Where an entry says
"perl prints", it was run, under perl 5.38.2, on 2026-11-24; the
language's oracle is 5.42 (D10), and step 0 reran every one there
(`briefs/claims.py`): all of them hold under 5.42.0.

## Scope

**D1. A new runtime for Perl 5, for a language that is modernized and
cleaned up, and not backward compatible.** *(User: "It does not need to
be a backwards compatible, rather I want to modernize and clean up the
language, and try to fulfill the promise of Perl 6 that never
arrived.")* It is Opal's goal again (`docs/NOTES.md` in
`stevan/pp`: "capture and distill the core essence of Perl, while
removing the cruft"; "not p5++ because we're taking stuff out as well
as adding"), on a different plan. It isn't a replacement for `perl`, a
way to run CPAN, or a compatibility project.

**D2. The core rule: erase and it's Perl.** *(User: picked from three
options, 2026-11-24.)* A program the compiler accepts is, once the
language's own annotations are stripped, a program perl 5.42 accepts;
and when it runs without faulting it prints what perl prints, byte for
byte. Cleaning Perl up means refusing a program at compile time or
faulting at run time, never giving it a different meaning. So `perl` is
the independent source of every expected output (D7, D10), and a
feature perl lacks is a numbered exception with tests of its own.
D12 to D16 work the rule out. Rejected: a Perl-shaped dialect that
changes meanings where Perl's are bad (`==` and `eq` unified, `foreach`
copying, new call syntax), because every expected output would then
need a hand-written model or a second implementation, and Chalk and
perl5-son show what an implementation of Perl without a trustworthy
oracle costs; a strict subset and nothing else, because it leaves no
room for types, roles or concurrency (D5).

**D3. The compiler is TypeScript run by Node as it is, and emits C,
linked with a C runtime into a native binary.** *(User: picked from
four options, 2026-11-24.)* The workbench's main line, so steps 0 and
1 of its template are the starting shape, and gcc, clang and the
sanitizers are three more oracles. It needs a closed world (D20).
Rejected: a tree-walking interpreter on Node (the host leaks: UTF-16
strings, doubles, its `RegExp`; each leak has to be found and
overridden); a bytecode VM in C (more machinery before the first
feature works); written in the subset and bootstrapped by perl, as
Chalk is (the slowest start: Chalk runs 2 of 288 of its own test files
natively, `BACKGROUND.md`).

**D4. The language starts from Chalk's subset.** *(User: "What is nice
about Chalk in particular is that it is the subset of Perl needed to
implement Perl, which is a good subset to start with.")* The subset as
Chalk declares it, `docs/chalk-grammar-spec.md` in `stevan/chalk`:
`class`, `field`, `method`, signatures, postfix dereference, `try` and
`catch`, lexical variables, and no `package`, `bless`, string `eval`,
typeglobs, `AUTOLOAD` or indirect object syntax. [`SURFACE.md`](SURFACE.md)
is that list worked through construct by construct, with what this
language does with each. Where Chalk's live pipeline accepts more than
its declared subset (it now takes whatever perl compiles, less what its
backend refuses), the declared subset is the one meant.

**D5. Of Perl 6's promises, three are planned and one is parked:
gradual types, roles and a metaobject protocol, and concurrency are
later steps; grammars and rules are not.** *(User: picked from four,
2026-11-24; grammars and rules were offered and not picked.)* Each is
proposed when its step comes (`PLAN.md`, steps 25 to 29). Types are
erasable, so D2 holds for them as it stands. Roles and concurrency
have no perl to agree with, so each will be an exception to D2 with a
model or a referee of its own. Concurrency constrains the runtime from
the start (D28). Parked, in `BACKGROUND.md`: grammars and rules,
multiple dispatch, macros, lazy lists, junctions.

**D6. No Sea of Nodes, no Earley parser, and the compiler need not be
written in Perl or host itself.** *(User: "I am not completely sold on
the Sea Of Nodes approach, and it does not need to be written in Perl
and self-bootstrapping either." The shape is a default.)* A
hand-written lexer and a precedence parser produce a plain syntax tree
with positions; the code generator walks it. An intermediate form comes
when a step needs one, and is proposed then. Rejected: Sea of Nodes
(reads float, so order exists only where a memory edge was placed by
hand, and Perl's effects are everywhere; perl5-son's last audit found
111 silent wrong answers in 847 fresh programs, every one on a graph
its verifier passed); an ambiguous grammar filtered by semirings
(Chalk's takes 126 seconds and 609 MB for a 15 KB file, and was set
aside as the producer of its IR); self-hosting as a goal (it stays
possible, since D4's subset is the one a compiler is written in, but
nothing is bent toward it).

**D32. The language is Curly.** *(User: picked, 2026-11-24.)* From
Opal's notes: "The name `curly` is the natural successor to `moe` and
Perl is known for having a lot of curly braces `{{{}}}` so it kinda
works." The driver is `curlyc`, and the oracle's variable
`CURLY_PERL`. A program is a `.pl` file, since it is Perl (D2); what a
file that carries type annotations is called waits for step 25.
Rejected: Opal (the 2025 attempt's name; this is a different design);
no name yet.

## Project

**D7. Golden tests' expected output comes from an independent source,
never from the compiler.** *(User; the workbench's D8, carried.)* Here
the source is perl wherever D2 says the two agree (D10), a hand
working for a fault or a refusal, and a model or a referee for an
exception to D2.

**D8. Examples bend to the language.** *(User; the workbench's D9,
carried.)* When a port needs a feature, the example changes or is left
out. This is the rule that keeps the cleanup: every port of an
existing Perl program will want something that was cut.

**D9. A commit that touches the implementation names a decision or a
plan step in its subject.** *(User; the workbench's D10, carried.)*

**D10. perl 5.42 is the independent source for every test in which the
language and perl agree, and a script holds the suite to it.**
*(User: accepted as proposed, 2026-11-24.)* A golden test is a `.pl` file that perl runs as it is. Each
has a kind, in a header comment, and `t/checks.py oracle` checks each
kind against perl:

- `same` (the default): perl compiles the file without a word
  (`perl -c`, nothing on stderr: D15), runs it with nothing on stderr,
  and its stdout and exit status are the `.expected`. It is run under
  eight hash seeds and all eight must match. And a `same` test that
  prints from `keys`, `values` or a hash in a list without `sort` is
  rejected by reading it, because seeds agree by luck on a small hash:
  two seeds give a two-key hash the same order about half the time
  (measured: 209 of 435).
- `dies`: an uncaught `die`. perl's stdout and stderr are the
  `.expected`, with `exit: 255`, and perl's own status must be 255
  (D12).
- `fault`: the `.expected` is by hand: what the program printed, then
  the fault's line, then `exit: 1`. The check requires perl to compile
  the file, runs the compiled program, and requires its stdout to be
  the start of perl's (D12), under each seed. A perl that doesn't
  finish in the time allowed fails the test: a fault test must be a
  program that ends under perl.
- `refused`: the `.expected` is the compiler's message, by hand. perl
  isn't consulted: it may run the program happily.
- `new`: an exception to D2. The decision that makes the exception
  names the model or referee the output comes from.

The perl is pinned (`CURLY_PERL`, 5.42.x, with 64-bit integers and
doubles, which `make doctor` checks), and the checks fail, not skip,
without it. The compiler is given the same path perl is, from the same
directory, since a `die`'s message carries it. How `warn` is tested,
and a program more than 100 calls deep (perl warns), are for steps 15
and 8 to say; until then no test does either. Rejected: a Python
referee for the whole language (a second implementation of Perl, the
cost D2 was picked to avoid); trusting perl's output without the
stderr and seed conditions (a warning means the language should have
faulted, D15, and a seed dependence means the test proves nothing);
two seeds (the first draft; measured, above).

**D11. A census of other people's probes, run at every step, with a
ratchet.** *(User, 2026-11-24: "Use them, perigrin already said it
was okay.")* Chalk and perl5-son hold about 3,000 one-line Perl
programs written to find wrong answers, each with perl's own output,
and a graded corpus of 441 more (`BACKGROUND.md`); perigrin has agreed
to their use. From step 11 they are copied into `t/census/` and run as the workbench's interpreter experiment ran its probes: not
golden tests, but a judge. Each gets a verdict: **SAME** (agrees with
perl), **REFUSED** (compile error), **LOUD** (a fault, having printed
only the start of what perl prints), or **WRONG** (anything else:
ran, didn't fault, and differed; or faulted after printing something
perl doesn't). The counts are kept in a
file; WRONG must be 0, and SAME may not fall. The verdict names are
theirs, and so is the rule that a named refusal is acceptable and a
silent wrong answer never is. Rejected: making them golden tests (they
test Perl 5, not this language, and most will be refusals); waiting
until the language is large (their lesson: a suite measures itself,
and only programs nobody wrote for the implementation find its wrong
answers).

**D103. `DIFFERENCES.md` is kept: where the language and perl differ,
by how Perlish what is lost is, how likely it is to be met, and
where; and `make test` holds it.** *(User, 2026-11-26: "lets start
writing a document to specifically list the parts where curly and
perl differ", and then "Let's add the differences file to the process
and organize it by perlish ness and likeliness to be hit and in what
context." The ratings, their three scales and the check are the
builder's defaults, and his to move.)* The log says why each thing
was cut and `SURFACE.md` what is done with each construct; neither
says what a Perl programmer will feel, or how the hundred small
refusals add up, which is the question of how Perlish the language
is. A row is what perl does, what the language does, and three
ratings: **Feel** (an idiom, a habit, an accident), **Met** (often,
sometimes, rarely) and **Where** (loops, subs, printing and nine
more); † marks a row where the language is stricter than it has to
be. `t/checks.py differences`, part of `make test`: every program in
the file is run under perl and under the compiler and does what its
row says; every rated row has ratings from the lists, a decision that
exists, and stands in the section its ratings belong to; and **every
decision in the log is cited in the file or listed there as saying
nothing to a Perl programmer**, so a step that adds a decision says
which before its tests pass. A step that takes a construct in, or
cuts one, moves its rows. The ratings are a judgement and nothing
checks them: the census's counts of what its probes are refused for
are the only evidence for Met, and lean toward old Perl. It decides
nothing: where it and an entry here disagree, the entry is right.
Rejected: a list by decision, the first draft (it reads as a
catalogue of edge cases and hides the four or five rows that change
how the language feels); the document with no check (the first draft
again: it would be wrong within a step).

**D331. Where each step stands is one table, `PLAN.md`'s "Where the
steps stand", and the decision browser draws it.** *(User, 2026-11-30:
"Lets improve the `make decisions` output. Currently it is difficult to
get a high level view of the status of a particular step", and then
"Go with your recommendations" on the options laid out; the five
states and the check's reading of the prose are the builder's
defaults.)* One row for each part of a step that is built, or not, as
a whole (17a, 17b and 17c; 22a to 22d), and one state of five:
**built**, **begun**, **proposed**, **next**, **outlined**. Before it,
which steps were built was said by hand in five places, and three
had drifted: `PLAN.md`'s Progress said steps 0 to 7, `DIFFERENCES.md`
said 0 to 16c and 22a to 22c, and the browser read "17. Classes (17a
done)" as all of step 17 done, while 17b and 17c are not; it could
read no other step at all, since a status was a heading's
parenthesis and `PLAN.md`'s built steps say "Built." in their text.
So the Progress paragraph went, `SURFACE.md` and `DIFFERENCES.md`
point to the table, and `CLAUDE.md`'s Status, the handoff in prose,
is held to it by `t/checks.py steps`, part of `make checks`: every
step built is named in its **Built** paragraph and none that isn't;
every step not built is named in **Not built**, where "23 onward"
names each from 23; a begun step may be in either; and **Next** names
the step that is next. `make decisions` draws the table as a Steps
view (`tools/decisions/README.md`): a strip of every step by its
state, the totals, and for each step what its documents say of it:
its decisions, `SURFACE.md`'s rows with its number, the sections that
are about it (`TRAPS.md`'s "Found proposing step 21b"), the sentences
that hand it something ("left for step N"), and, given
`t/census/census.json`, the probes refused until it lands. The table
is the authority, and the rest is read from prose, best effort, and
said to be. Rejected: reading each step's state from the prose
(17a's "built" and 17b's "not" are in one paragraph, and the reading
would break as the prose is rewritten); a status on each step's
heading, which the browser read already and is a64-slight's way, as
the source (it would mean a heading for every part of a step, and
the state of the whole would be scattered over a thousand lines;
the browser still reads such headings where a project has no table);
keeping the other restatements and checking each (two are sentences
nobody needs once the table exists: cutting them is simpler than
holding them); history, when each step began and landed, from the
commits (wanted later, perhaps; the JSON has room for it).

## The core rule, worked out

**D12. What agreement means: when a program ends normally, its stdout
and exit status are perl's; when it faults, its stdout up to the fault
is the start of perl's.** *(User: accepted as proposed, 2026-11-24.
D46 says what it promises of a perl that runs out of memory as it
compiles: nothing.)* Ending normally is falling off
the end, or `exit`. The second half is the whole rule in one line: the
language may stop early and loudly, and may not say anything perl
wouldn't have said. stderr is the language's own: a fault's text and a
warning's needn't match perl's. A program that ends with an uncaught
`die` exits 255 with the message on stderr, as perl does when `$!` and
`$?` are 0; perl's choice of status from `$!` isn't followed.
Rejected: matching stderr (perl's messages are not a language, and
most of them become faults); matching the status of a `die` (it would
drag in `$!` after every system call).

**D46. perl running out of memory as it compiles is outside what D12
promises.** *(User: picked from two options, 2026-11-25; found by the
review of step 3, T102.)* perl works a constant expression out as it
compiles, so `say "before"; say "b" x 999999999999999;` prints nothing
under perl: it stops for lack of memory before the program starts
(`panic: fold_constants`). The language prints `before` and then
faults, `repeated string too long`, which is not the beginning of what
perl printed. D12 stands as it reads for a perl that has the memory
for what the program asks; what a perl without it does, and when, is
the machine's and not the language's. Only a constant count is
affected (until step 5 they all are), and no test asks perl for a
long string. Rejected: having the compiler work constant counts out
and refuse the program (D12 exact, at the price of a constant folder
the language doesn't otherwise need, which would have to agree with
perl's about what a constant is).

**D13. Three ways to stop, and only one can be caught.** *(User: picked from three options, 2026-11-24.)*

- A **refusal** is a compile error: `FILE:LINE:COL: message`, and no
  binary. Everything the language cuts from Perl that can be seen in
  the source is a refusal.
- A **fault** ends the program at run time: stdout is flushed, then
  `fault: MESSAGE at FILE line N.` on stderr, exit 1. A fault is not
  an exception: `try` doesn't catch it, since a program that caught one
  and carried on would print what perl never would (D12).
- A **`die`** is Perl's, and `try`/`catch` catch it, as in perl.

Where perl itself dies (`Illegal division by zero`, a wrong number of
arguments, a method that isn't there, not a reference), the language
faults. So `try { 1 / 0 } catch ($e) { ... }` faults where perl would
run the `catch`. Rejected: perl's runtime errors as catchable
exceptions carrying perl's text (every message perl has would become
part of the language, to the byte, since a program can print `$e`);
catchable with a value that faults when printed (sound, and no
catalogue of messages, but a kind of value perl doesn't have); faults
catchable with their own text (breaks D12). To revisit with
concurrency (D5): a fault ending the task it happened in, not the
program, with a supervisor told, is where this wants to go.

**D14. Where perl's answer changes from run to run, the language pins
its own. Where perl's answer only looks arbitrary, the language
follows it.** *(User: accepted as proposed, 2026-11-24.)* The first kind is outside the
agreement: the
order of a hash's keys (D27); a reference's address, and so what a
reference prints as, numbers as, or sorts as; the real time, an
unseeded `rand`, the process id; the text of a system error. Where
it's cheap the language refuses or faults (a reference used as a
string faults, and so does `<` or `<=>` on one), and the tests keep
away (D10).

The second kind is not unspecified, and is followed. **An operand that
is a variable or an element is read when its operator runs, not when
it is reached.** perl puts the variable itself on its stack and reads
it late, so with `my $total = 5; sub step() { $total += 100; return 1
}`, `say $total + step()` prints 106; `say f(1), $r->[0], f(0),
$r->[0]`, with `f` storing its argument in `$r->[0]`, prints `1000`;
and `$a[0] + ($a[0] = 10) + $a[0]` is 30. So the generated C never
copies a variable into a temporary: the operands that are calls or
operators are evaluated left to right into temporaries, and the
variables and elements are read at the operation. It is the cheaper
code as well. What that leaves is an expression that reads an element
and, in a later operand, removes or replaces the container that held
it; step 9 finds whether that can be a fault, and the tests keep away
until then.

`sort`'s comparator is the same kind of thing: perl makes the same
comparisons in the same order on every run, so a comparator with an
effect shows. Step 10 chooses between running the comparator with
everything frozen, so that an effect faults, and porting perl's merge,
as Chalk did. `sort` is stable, as perl's is.

Rejected: evaluating every operand to a value, left to right. That
was this entry's first draft, which called perl's late reads
unspecified on the strength of `perlop`'s note about `$i++ + $i++`. A
review refuted it with five everyday programs that change a variable
once, the first of which is above. Also rejected: perl's hash order
for a fixed seed (D27).

**D15. Where perl would warn at run time, the language faults; where
perl would warn at compile time, it refuses.** *(User: picked from three options, 2026-11-24.)* `"abc" +
1`, `my $u; $u + 1`, `"x: $u"`, `substr` past the end: perl warns and
carries on with a guess; the language stops. `say (1 + 2) * 3;` and
`my $x; my $x;` draw a warning before the program runs, and are
refused. This is most of the cleanup, and the warnings `use v5.42`
turns on are its list: a `same` test must leave perl's stderr empty,
compiling and running (D10), so the suite can't hold a program that
warns. The language also faults in some places where perl is silent,
because it cut what perl does there (string increment, a reference as
a string, a list-shaped return in a scalar call, reading through
undef); those are the rows marked Fault in `SURFACE.md`, and they are
a list. What perl does silently stays: `"12" + 1` is 13, `"3 " + 1` is
4, `$count{$word}++` on a missing key is 1, `$total{$k} += 5` and
`$s .= "x"` on undef don't warn and work. Exceptions, each for its
reason: the recursion warning at 100 calls deep (D67: nothing
happens there, and `no warnings 'recursion';` keeps perl quiet), and
warnings about experimental features. Rejected: perl's guesses, with a warning (the
cruft D1 is about, and every guess would then have to be implemented
exactly); undef as an empty string in silence, with only the numeric
guesses faulting (friendlier to code that prints, but two rules, and
tests that have to tolerate perl's warning); a new, stricter rule of
the language's own for what converts to what (it would have to be
modelled; perl's warnings are already the line a careful Perl
programmer holds).

**D16. A program begins `use v5.42;`, and the pragmas are a closed
list.** *(User: accepted as proposed, 2026-11-24.)* That line is what makes the file
mean the same
thing to perl: strict, warnings, `say`, signatures, `try`, the Unicode
string rules, and a source that is ASCII unless `use utf8` follows.
Accepted besides: `use utf8`, `no warnings 'recursion'` (D67), `use experimental 'class'` (and the other
experimental names a step brings), and `use` of a module of the
program's own (step 18). `no strict`, `no warnings`, `use integer`,
`use bytes`, `use constant` and any other pragma are refused until a
step proposes them. Rejected: implying the line (the file would then
mean something else to perl, and D2 is about the file).

**D33. A line that starts `#!` is refused, the first line or any
other.** *(User: confirmed 2026-11-24; taken as a default at step 0.)* perl takes switches from
such a line, after any blanks, when it is line 1: under
`#!/usr/bin/perl -n`, `use v5.42; say 42;` prints nothing when stdin
is empty and `42` once for each line when it isn't; and a `#!` line
without the word `perl` in it names a program perl runs in its own
place (T72). A compiler that took the line for the comment it looks
like would print `42`: a WRONG, at step 0, which is why this couldn't
wait to be proposed. And line 1 is whichever line perl is calling 1: a
`# line 1` comment makes the next line that (and so, the review that
found this reports, does a file of 2^32 lines, perl's counter being 32
bits), so the refusal can't stop at the first line. (The first build
did stop there.) After code on its
line, `say 1; #!x`, it is a comment to perl and is one here. Rejected: reading the switches (`-n` loops over
stdin and `-l` makes `print` end its line: each switch is another
language, and the cruft D1 is about); allowing the line when it holds no switch
(`#!/usr/bin/perl`, or `#!/usr/bin/env perl`, which is how a script is
made runnable; it needs perl's own rule for what counts as a switch
and as the word `perl`, and a compiled program isn't run that way);
refusing `# line` comments and leaving `#!` alone after the first line
(it doesn't cover the long file, and what a line directive means is
step 15's to propose, T74).
Fair to revisit: allowing a first line with no switch is small if
it's wanted.

**D34. A fault names the line its statement starts on.** *(User:
confirmed 2026-11-24; taken as a default at step 1.)* `fault: MESSAGE at FILE line N.` needs an N,
and D13 doesn't say which. The statement's first line is where perl
points for the same mistake (`say 2`, `+ 5 % 0`, `+ 3;` over three
lines dies `Illegal modulus zero` at the line of the `say`), and it is
one store before each statement in the generated C. A fault's text is
the language's own (D12), so nothing depends on agreeing with perl
here; step 15 has to agree with it for `die`, byte for byte, and will
say then whether the two can share the rule. Rejected: the line of the
operator that faulted (more exact in a long statement, and a store
before every operation instead of every statement; cheap to change to
if it's wanted).

## The language: what the cleanup cuts

**D17. Values flow; containers don't.** *(User: picked from three options, 2026-11-24.)* Perl passes and
iterates over containers, so a write can reach back through an
argument, a loop variable, `$_`, or a `map`. That is the largest class
of wrong answers in perl5-son's audits (52 of 111 in the last one)
and, for a programmer, action at a distance. Raku's answer was
read-only bindings, and it is this language's:

- `@_` is refused; a sub has a signature, and its parameters are
  copies (as perl's signatures already are). *(D105: or it has no
  signature, and then takes any arguments and sees none.)*
- A `foreach` variable, `$_`, and `sort`'s `$a` and `$b` are
  read-only: any use of one in a position that can change it is
  refused. That is every assignment, `++`, `s///`, `tr///`, `chomp`,
  `chop`, `undef`, four-argument `substr`, and a place on the left of
  a list assignment; the positions come from the table of builtins
  (D29), not from this sentence. (In perl, `for my $x (@a) { $x *= 2
  }` rewrites `@a`, and so does `chop $x`.)
- While a `foreach`, `map` or `grep` runs, every array and hash whose
  elements can reach its list is frozen: storing into one or resizing
  it faults. So a copy and an alias can't be told apart. perl's
  aliases reach a list through more than an array's name: through
  `grep`, `sort`, `reverse`, a slice, `values`, a hash in a list, an
  element, a ternary and a comma list. (In perl, `for my $x (sort {
  $a <=> $b } @a) { $a[0] = 7; say $x }` shows the 7.) `keys`, a
  range, `map`'s results, `splice` and a sub's return are copies and
  freeze nothing, so `for my $k (keys %h) { $h{$k}++ }` is as in
  perl. The freeze is a count, since a sub can recurse over the same
  array, and is released on every way out, a `die` included. Freezing
  too much is only ever loud.
- A reference to a loop variable or to `$_`, and a closure that
  captures one, are refused until step 14 proposes what they mean:
  the freeze ends with the loop, and perl's alias doesn't. (In perl,
  `for my $x (@a) { push @s, sub { $x } }`, then `$a[0] = 9`, then
  `$s[0]->()` gives 9; and `push @r, \$x` lets `${ $r[0] } = 7`
  rewrite `@a`.) Copying first, `my $y = $x`, is the same in both.
- A `foreach` over a list that names a scalar variable directly,
  `for my $x ($p, $q)`, is refused until step 9 proposes what it
  means: perl aliases `$p`, and nothing can be frozen.
- No lvalue subs, no `substr`, `vec` or `pos` on the left of `=`, no
  assignment to a ternary or to an assignment, no reference to an
  element (`\$a[0]`, `\$h{k}`), no `local`.

Rejected: aliasing as perl has it (every element becomes a box with an
address, which is how perl is built and why it is hard to compile);
writes through the variable of a `foreach` over one named array,
compiled as a loop over indexes (it keeps the commonest idiom, `$x *=
2 for` an array, and is a special case to explain: `@a = map { $_ * 2
} @a` says it without one); copying without freezing (silently differs
from perl, against D2).

**D18. Context is syntax. A sub can't see how it was called, and a
list-shaped `return` reached from a scalar call faults.** *(User: picked from three options, 2026-11-24.)*
Whether an expression is in list, scalar or void position is read off
the source, as in perl: `my $n = @a` is the count and `my ($f) = @a`
the first. What goes is context leaking through a call. In perl a
`return` is evaluated in the caller's context, so with `sub a { my @a
= (42); return @a }`, `my $x = a()` is 1, the count, and `return (4,
5, 6)` gives 6. Here a call carries a hidden flag with perl's three
values, list, scalar and void, and:

- A `return` whose expression is **list-shaped** faults when the flag
  says scalar. List-shaped is defined on the tree: an array, a hash, a
  comma list, a slice, a range, a list assignment, a list repeated
  with `x`, any builtin the table says returns a list (`map`, `grep`,
  `sort`, `keys`, `values`, `reverse`, `splice`, and more as steps
  bring them); and a ternary, `||`, `&&`, `//`, `or`, `and`, brackets
  or a `do` block with a list-shaped arm. (`return $c ? @a : 0` gives
  3 in perl for a three-element `@a`.) Each step that brings a
  builtin says which side it is on.
- `return f()` passes the flag on.
- Under void nothing faults: `f();` is fine whatever `f` returns.
- A sub's last expression, where it ends without a `return`, is
  treated the same.
- A sub whose last statement is an `if`, `unless`, a loop or a block
  has no value here: reaching its end and having the value used
  faults. (perl returns the last thing evaluated, which is the
  condition: `sub f($x) { if ($x) { "yes" } }` gives 0 for `f(0)`.)
- A sub called as an `if`'s test is a scalar call, so `if (f())`
  faults when `f` returns an array. `my @r = f(); if (@r)` says what
  was meant.
- `wantarray` is refused.

Rejected: perl's rule (a sub with two meanings; Chalk compiles a sub
once per caller context for it); agreeing where perl's answer is a
count or a last element and faulting only on the strange ones (more of
Perl kept, and every list builtin then needs its scalar meaning built
and tested, to carry something types will forbid); a list-shaped
return giving its
single value when it has exactly one (differs from perl, which gives
the count: the case above); refusing scalar calls of such subs at
compile time (needs the types of step 25, which will then turn this
fault into a refusal).

**D19. One object system, `class`, `field`, `method`, `ADJUST`,
`:isa`, `:param`, `:reader`; and `package`, only as a namespace for
subs.** *(User: picked from three options, 2026-11-24; the agent had
recommended `class` alone.)* A file may say `package Name;` to name
the subs it defines, which is how most Perl is written and is what
`use Name;` then loads (step 18). That is all a package is: no
`bless`, no `@ISA`, no `our` and no package variables, no `AUTOLOAD`,
no `DESTROY`, no `can` as a way to find code, and nothing that reaches
the symbol table. A sub in another package is called by its full name,
`Name::f($x)`, until step 18 proposes imports. Objects are `class`'s
alone, which is what Chalk kept, the one part of Perl it kept
unmodified. Roles and the metaobject protocol come by proposal (D5).
Rejected: `class` alone (it leaves the question of how a file of plain
subs is named to step 18, and the answers there were a class of subs,
as Chalk writes them, or this); both object systems (two ways to do
everything, and `bless` changes what a value is after others hold
it).

**D20. A closed world, in two phases.** *(User: accepted as proposed, 2026-11-24.)* The compiler sees
the whole program before any of it runs. String `eval`, `do FILE`, a
`require` at run time, `BEGIN` and the other phase blocks, source
filters and `__DATA__` are refused. Block `eval` is refused in favour
of `try`, which is what perl 5.42 has for it. Allium's triage of perl's
opcodes had already marked string `eval`, block `eval` and `do FILE`
Prohibited, and a closed world is what D3's compiler needs. Rejected: `BEGIN` as compile-time evaluation (a good
idea, Chalk's "fold only what cannot differ between build and run",
and a proposal for later, not a default).

**D21. Where perl's parser guesses, the language doesn't.** *(User: picked from three options, 2026-11-24.)*
The parser never needs to know what has been declared to know how to
read a line.

- A call of a sub the program defines has brackets: `f($x)`. Without
  them it is refused.
- A closed table of builtins may be written without brackets (`say
  $x`, `push @a, $x`, `return $x`, `die "..."`, `map { ... } @a`),
  each with the shape of its arguments in the table.
- The table holds every name perl gives a meaning to, keywords,
  builtins and quote operators, whether the language has it or not,
  and a program may not define a sub with one. perl would ignore the
  definition: `sub q($x) { ... }` then `q(5)` is the string `5`, and
  a program's own `say`, `print` or `defined` is never called, all in
  silence.
- A builtin's name, then brackets, then an operator is refused: in
  perl `say (1 + 2) * 3;` prints 3.
- `sort` followed by a name or a scalar is refused: in perl `sort
  dbl(3, 1, 2)` uses `dbl` as the comparator.
- `my` under a statement modifier, or in the right operand of `&&`,
  `||`, `//` or `?:`, is refused: in perl `my $x = 10 if $c;` leaves
  the last call's value in `$x` when `$c` is false.
- A named sub stands at the top of the file and names only variables
  declared there, until step 14 proposes more: perl binds a named sub
  to the first instance of a variable in a loop or an enclosing sub.
- No indirect object syntax, no prototypes, no `&f` forms, no
  barewords as strings, except before `=>` and as a hash key in
  braces.
- Where perl looks ahead to guess, a block or a hash after `map`, a
  filehandle or a value after `print`, a regex or a division after a
  word, the language takes one reading fixed by the table and refuses
  the shapes where perl's guess could be the other.

Chalk's hardest parsing came from here: list operators took two
rollbacks, and its lesson was that being a builtin is a fact about
names, not grammar. Opal had dropped bracketless calls in its last
commits for the same reason. Rejected: perl's rule that a predeclared
sub may be called without brackets (parsing would depend on the order
of declarations); brackets on the builtins too, `say($x)` and
`push(@a, $x)` (it removes list-operator parsing and its traps
outright, and no longer reads as Perl).

**D22. The core is small, and the rest is libraries or gone.**
*(User: accepted as proposed, 2026-11-24.)* The core: values, variables, control, subs, classes,
strings, lists, hashes, references, regexes, `say`, `print`, `die`.
Files, directories, the environment and processes are libraries with
perl's own names (`open`, `close`, `readline`), each brought by a step
that proposes it; sockets and the system databases wait for someone to
want them. Gone for good: formats, `tie`, `dbmopen`, `each` and the
iterator a hash carries, `reset`, `dump`, `lock`, one-argument
`select`, System V IPC, `study`, `$[`, and the punctuation variables
that set global behaviour (`$,`, `$\`, `$/`, `$;`, `$"`). This is
Allium's triage (248 of perl's 415 opcodes Core, 84 IO, 42 OS, 10
Processes, 24 Deprecated, 7 Prohibited) and the 2007 conversation in
Opal's `docs/HISTORY.md` ("no reason I/O shouldn't be a library that happens
to be in core"). Rejected: nothing in particular; the list is a
default and each item is cheap to argue.

## Values and memory

**D23. Numbers are Int, 64 bits signed, and Num, a double; an Int
result that doesn't fit faults; and which of the two a result is
follows perl, by a rule step 2 has to pin down against perl before it
builds.** *(User: picked from three options, 2026-11-24: fault where a
number's history would show. Step 2 confirms the exact line with a
model before building.)* The first three parts are simple, and a review checked the
Int half: Python's integers and perl agree on 6,286 edge cases of `+`,
`-`, `*`, `%` and unary minus. Where perl moves an integer past 2^63
into an unsigned or a float (`9223372036854775807 + 1` prints
`9223372036854775808`, and `5_000_000_000 * 5_000_000_000` prints
`2.5e+19`), the language faults `integer overflow`: it has no unsigned
integers and doesn't round in silence. A Num prints as perl prints it,
to 15 significant digits. `%` works on integers and takes the sign of
its right operand (`-7 % 3` is 2).

The last part is where perl's implementation shows. All of these were
run:

- perl picks integer or float arithmetic by the operands' *values*.
  A float that is a whole number below 2^53 is used as an integer:
  `1e15 + 1` is `1000000000000001`, `1e15 * 10` is
  `10000000000000000`; but `1e16 + 1` is `1e+16`. This is Chalk's
  finding. A rule by type would not agree with perl.
- Neither `/` nor `**` has a one-line rule. `7 / 2` is 3.5.
  `4000000000000000 / 2` prints `2e+15`, a float, and
  `18014398509481984 / 2` prints `9007199254740992`, an integer.
  `10 ** 15` and `7 ** 20` are exact integers; `2 ** 50` prints
  `1.12589990684262e+15`.
- An Int and a Num compare as floats: `9007199254740993 == 2 ** 53`
  is true.
- **A number remembers having been used as an integer.** `my $x =
  1e15; say $x;` prints `1e+15`. After `my $y = $x + 1;`, `say $x`
  prints `1000000000000000`. Reading the variable changed how it
  prints, and a comparison, `%`, `int`, an array index or a `sort`
  does the same.
- **So does a string.** `"1e16" + 1` is `10000000000000001`, where
  the literal `1e16 + 1` is `1e+16`; and after `$h > 0.5`, the same
  `$h = "1e16"` gives `1e+16`.

The last two are the history a value carries in perl, and the language
can't both ignore it and never be WRONG. Step 2 writes the model that
enumerates the operators over the edge values, and confirms where the
faults go. Decided: a whole Num of magnitude 10^15 or more faults when
it is made a string (printed, joined, used as a hash key), which is
the only place its history shows (**step 2 measured it: D36 draws the
line at 10^15 up to 2^53, and D35 is the rule for which results are
Int and which Num**); and a string that isn't written as
a plain integer and whose value is whole and 2^53 or more faults when
used as a number. Both are loud and narrow, and the first makes `say
1e15` a fault. Rejected: doing as perl does, storing the integer back
into whatever was read (exact, and the cruft D1 is about: reading a
variable would change it).

Rejected already: unsigned integers (perl's implementation, not Perl
the language); integer division for integer operands (not what perl
prints); a pure rule by value, in which a whole Num below 2^53 simply
is an Int (it would print `1e15` as `1000000000000000`; this was the
first draft of this entry, and perl refuted it); "`**` gives a float"
and "`/` gives a whole result as an integer" (the second draft; a
review refuted both); bignums (machinery; a proposal if ever).

**D35. An operation is done on whole numbers when both operands are
integral, and on doubles otherwise; an operand is integral when it is
an Int, or a Num that is whole and below 2^53.** *(User: accepted as
proposed, 2026-11-24; step 2, Q2. It finishes D23. **Amended by D45**:
in `+`, `-` and `*`, an Int of 2^53 or more that is exactly a double
faults beside a whole Num or a string.)* This is perl's
own rule, from its source (`SvIV_please` and the operators in `pp.c`)
and then run: `docs/briefs/step2-perl-numbers.py` has it written out
and agreeing with perl on 129,801 operations. Operator by operator:

- `+` and `-`: both integral, the exact answer, an Int, or `integer
  overflow`. Otherwise the doubles added, a Num.
- `*`: both integral, the exact answer, an Int if it fits. If it
  doesn't: two Ints overflow (D23); so does an answer from 2^63 to
  2^64 - 1, which perl keeps as an unsigned integer the language
  doesn't have (`1e10 * 1e9`); beyond that the doubles are multiplied
  and the answer is a Num (`1e10 * 1e10` is `1e+20`). Otherwise the
  doubles multiplied, a Num.
- `/`: the doubles divided, a Num, so `6 / 2` is the Num 3; except
  that an Int past 2^53 which the right operand divides exactly gives
  the exact Int. By zero: `division by zero`.
- `**`: both integral and the power 0 or more: a base of 0, 1, -1 or
  plus or minus a power of two gives a Num, exact; any other base
  gives the exact Int when the bits in the base times the power are
  at most 64 (or `integer overflow`); otherwise, and in every other
  case, C's `pow`, a Num.
- `%`: each operand cut to its whole part, which must be an Int
  (`modulus of a number outside the integers` if not), then as step
  1. `10 % 3.7` is 1.
- Unary `-`: an Int negated, or `integer overflow` for -2^63; a Num
  with its sign changed.

For `+` and `-` this is a little stricter than perl, which gives a
float when a whole Num carries an Int past -2^63; the case needs an
Int within 2^53 of an end, and one sentence covers it. Rejected:
faulting whenever whole-number arithmetic leaves the Ints, Num or not
(one sentence instead of three, and `1e10 * 1e10` and `1.5e10 * 1e10`
fault, both being whole: float programs would trip on it); a rule by
type, in which an Int and a Num always make a Num (D23 turned it
down: it prints `1e15 + 1` as perl doesn't, so it would have to fault
on every whole answer of 10^15 or more).

**D36. A whole Num from 10^15 up to, not including, 2^53 faults when
it is made a string.** *(User: accepted as proposed, 2026-11-24; step
2, Q1. It replaces the line D23 drew at "10^15 or more".)* perl marks
a value that has been used as an integer, and
`docs/briefs/step2-history.pl` looked for where the mark shows: 41
values, 17 earlier uses, 31 later looks. Two places. A whole Num in
this range prints as `1e+15` before and `1000000000000000` after, and
so do its negation and its decrement. And the negation of a Num zero
is a negative zero before and an integer zero after, which `atan2`,
`sprintf("%g")` and a negative power can tell apart (T79: steps 16
and 22 fault there). Below 10^15 the two ways of printing are the
same digits; at 2^53 and beyond perl never takes a Num for an
integer, so `say 1e16` and `say 2 ** 62` print one way always, and
print. The language's values carry no mark, so in the range it stops:
`fault: a whole float this size prints two ways in perl (add 0 to
print the integer)`. `+ 0` makes the Int, in perl and here. So `say
1e15;`, `say 2 ** 50;` and `say 4000000000000000 / 2;` fault. Rejected:
D23's own line, 10^15 or more (one bound to remember, and `say 1e16`
faults for nothing).

**D37. A Num is finite.** *(User: picked from three options,
2026-11-24; step 2, Q3.)* A result that would be an infinity faults
`float overflow`, and one that would be a NaN faults `not a number`;
a float literal too large for a double is refused. It is what the
Ints do at their ends (D23), and it keeps a family of perl's oddest
answers out of every later step: `NaN <=> 1` is undef, `-7 %
(9**9**9)` is `Inf`, the strings `"inf"`, `"nan"` and `"Infinity"`
are numbers, and a negative zero shows through `0 ** -1`. The cost is
`my $min = 9**9**9;`, the idiom for "larger than anything", which now
stops, loudly. (perl 5.40's own `inf` and `nan` builtins are
experimental and warn.) Rejected: both as values, as perl has them
(every later step then owes perl's answer for each); infinity a value
and NaN a fault (keeps the idiom, and needs `0 ** -1` to fault as a
division and `%` to refuse an infinity).

**D38. Numeric literals: perl's, less two.** *(User: accepted as
proposed, 2026-11-24; step 2, Q4.)* In: decimal integers; `1.5`, `.5`,
`1e3`, `1.5e-3`, `1E3`, each a Num, read to the nearest double; hex,
binary and octal as `0x1F`, `0b101`, `0o17`, in either case, up to 32
bits (past that perl warns `non-portable`, and D15 refuses); an
underscore between two digits (`1_000`, `0xff_ff`). **Cut: octal by a
leading zero** (`017`; `010` is 8, the trap T24 was written about, and
`0o17` says it plainly), so a leading zero stays the refusal it has
been since step 0. **Cut: `1.`**, a point with nothing after it
(nobody writes it on purpose, and from step 3 a dot after a number is
concatenation: T78). Refused with nothing to choose: a hex float
(`0x1p3`, Later in `SURFACE.md`); a number hard against a dot, a
letter or another number (T62, T78); a digits-only literal past 2^63
- 1, which perl makes an unsigned integer and then a float in silence
(T81); an underscore anywhere else (T82). Rejected: all of perl's
forms (two more ways to be surprised, and nothing gained).

**D39. A program that prints a character past ASCII says `use open
':std', ':encoding(UTF-8)';`, and the oracle runs perl plain.**
*(User: accepted as recommended, 2026-11-24; step 3, Q1. It replaces
the `-CSDA` of D10 and D24.)* D24 made the streams UTF-8 and had the
oracle run perl with `-CSDA` to make perl agree, but then the file
alone didn't say what perl prints: plain `perl FILE` prints `é` as the
one byte E9, and `☺` as UTF-8 with a `Wide character` warning. So the
line joins the closed list of pragmas (D16), at the top, in that one
spelling (either kind of quote); with it plain perl prints UTF-8, and
so does the language. Without it, printing a character past ASCII is
a fault, `a character past ASCII printed without 'use open'`. A
program that prints only ASCII needs nothing, and a program may build
and measure any string without it. The oracle runs `perl FILE` with no
switches, which is D2 as written. (It is also the line Stevan's own
style asks for.) Rejected: nothing in the file, and a footnote on D2
("with perl's streams as UTF-8"); the line required in every program
(no fault to explain, and three lines of preamble on `say 42;`).
Other spellings perl takes, `use open qw(:std :encoding(UTF-8))` and
`':utf8'`, are refused: each is another thing to read, and `:utf8` is
perl's lax encoding.

**D40. A string is a number when it is written as one of the shapes
perl takes in silence, and which number it is turns on how it is
written.** *(User: accepted as recommended, 2026-11-24; step 3, Q2.
It finishes D23's "a string that looks like a float".)* The shapes:
blanks (space, tab, newline, carriage return, form feed, vertical
tab), a sign or none, digits with a point among them or not, an
exponent or none, blanks; so `"12\n"`, a line just read, is 12.
Anything else is `fault: not a numeric string`: perl warns on `""`,
`"abc"`, `"12abc"`, `"0x10"` and `"1_000"` (D15), and takes `"Inf"`,
`"NaN"` and `"0 but true"` in silence, which fault here all the same
(D37 for the first two; the third is one special case of perl's, for
`ioctl`). Then:

- **Digits only** (`"12"`, `" -12 "`, `"012"`, which is 12): the Int,
  or `integer overflow`: past the Ints perl goes on as an unsigned
  integer and then a float.
- **With an exponent** (`"1e3"`): the nearest double (or `float
  overflow`). Whole and below 2^53, the Int: perl gets there by either
  route. Whole and 2^53 or more (`"1e16"`), a fault: perl has the
  integer or the float, and `"1e16" + 1` prints `10000000000000001` or
  `1e+16` (T38). Otherwise the Num.
- **With a point and no exponent** (`"1.5"`, `"3.0"`, `"5."`): the
  Num. When it is whole and below 2^53, `"3.0"`, it is **soft**: perl
  adds it as a float until the string has been used as a float, and as
  an integer after (T83). So beside an integral operand, `+ - * / **`
  are float arithmetic, which is perl's answer for a string with no
  past, and fault when whole-number arithmetic would have given
  another: when either whole number, or the exact answer of `+ - *` or
  of `**` to a power of 0 or more, is 2^53 or more. `"3.0" + 1` is 4,
  `"10.00" * 3` is 30, and `"3.0" + 9007199254740990` faults.
- **A minus before a string**: the string must be a number, and the
  answer is the Num. It faults for a whole number of 2^53 or more
  (perl negates digits as an integer or as a float, by the string's
  past), and for a string whose first character is `+`, which perl
  negates as text: `-"+0"` is the string `-0` (T85). `-"foo"`, perl's
  `-foo` (T47), faults as not a number. A plus before a string is the
  string.

- **Where a whole number is wanted** (a count, a position, `chr`'s
  argument), a string with a point whose digits before the point are
  not its number cut toward zero is a fault: `"1.99999999999999999"`
  is the double 2, and perl takes the 1 or the 2 by the string's past
  (T103, found by the review of this step).

`docs/briefs/step3-strings-as-numbers.py` holds the rule to perl under
every past of every operand, 41,594 operations of which perl has more
than one answer for 9,596: the rule never gives a value perl doesn't.
The review's own search, 82 million cases, found the one hole above
and no other.
A value has no past here, which is the point. Rejected: a string with
a point or an exponent that is whole is not a number at all (one
sentence, and a price list read from a file stops at `"10.00"`).

**D41. `length`, `uc`, `lc`, `ord` and `chr` are perl's named unary
operators, with brackets or without; `substr` and `index` take
brackets.** *(User: accepted as recommended, 2026-11-24; step 3, Q3.)*
Without brackets a named unary operator's argument is everything that
binds tighter than its row of perlop's table: arithmetic and the dot,
so `length "abc" . "de"` is 5, and `length "abc" + 1` is
`length("abc" + 1)`, a fault (T87). With brackets, hard against the
name or after a blank, they are the whole argument: `length ("ab") .
"c"` is `2c`. `substr` and `index` take two or three arguments, in
brackets always: perl allows `substr $s, 0, 1`, the list-operator
parsing D21 is wary of, for a spelling nobody uses. Their edges are
perl's, enumerated by the model: `substr` with a start past the end
faults `substr outside of string`, and so does a piece that starts
and ends before the beginning (perl warns of both, and gives undef);
any other piece is moved in to what the string has. `index` moves its
position into the string. `uc` and `lc` change the ASCII letters and
fault on a character past ASCII, until a step brings perl's tables
(T45). **Found building it**: perl warns that `length - 5` and
`length-5` are ambiguous (it reads them as `length(-5)`), so after a
named unary operator a sign must be on the name's line, with a blank
before it and none after, `length -5`, or in brackets; refused
otherwise. And where a whole
number is wanted, a count or a position, the number is cut toward
zero and must then be an Int: perl's own cut of a float past the Ints
is whatever the machine gives, `substr("abc", 0, 1e30)` being `ab`.
Rejected: brackets required on all seven (it no longer reads as
Perl); `substr` and `index` without brackets as perl has them.

**D42. A character is a Unicode scalar value.** *(User: accepted as
recommended, 2026-11-24; step 3, Q4.)* 0 to U+10FFFF, less the
surrogates. perl's strings hold any number as a "character", a
surrogate or anything below 2^63, built in silence and warned of when
printed (T88). Here `chr` of anything else faults `not a character`,
and such an escape in a literal is refused. A number below zero
faults too, before it is cut, so `chr(-0.5)` does: perl warns and
gives U+FFFD. The 66 noncharacters (U+FFFE and its kin) are
characters, and printing one is a fault, `a noncharacter printed`,
because perl warns there (D15). Rejected: anything in a string, as
perl, and the fault only at printing (every later step would owe
perl's answer for a string no encoding can hold).

**D43. The escapes of a double-quoted string: perl's, less what it
warns about and what needs interpolation.** *(User: accepted as
recommended, 2026-11-24; step 3, Q5.)* In: `\n \t \r \f \b \a \e`;
`\\ \" \$ \@`; `\x41` (two hex digits) and `\x{263A}`; octal, one to
three digits, `\0 \12 \101`, and `\o{101}`; `\N{U+263A}`; and a
backslash before any other punctuation mark or a space, which is that
mark. An unescaped `$` or `@` is refused until interpolation (step
16, T34). In single quotes a backslash is itself, except before a
backslash or the quote. A string may run over lines. Refused: a
backslash before any other letter or digit (`\q`, `\8`: perl warns);
`\x` with no digits and `\x{}` (perl gives a NUL, in silence: T86);
`\c`; `\N{name}`, which needs every character's name; `\U \L \u \l
\Q \E \F`, which belong with interpolation; anything but digits
between the braces (perl takes blanks and underscores there).
**Found building it**, each a refusal where the proposal had said In:
`\x` with one hex digit (perl warns `Non-hex character terminates \x
early` unless the string ends there, so it is two digits or braces);
an octal escape of fewer than three digits followed by `8` or `9`
(perl warns likewise); and a backslash before a tab or the end of a
line, which perl takes in silence and nobody means.

**D44. The small things of strings: `x` is a word of its own; a dot
after a value joins; `print`.** *(User: accepted as recommended,
2026-11-24; step 3, Q6.)* `"ab" x 3`: perl takes `"ab" x3` too, and
stops at `$s x3`, where `x3` is a word to it (T57), so `x` hard
against a digit is refused; `x=` is the assignment and refused as
that. The count is cut to a whole number; a count below zero, before
it is cut, faults `negative repeat count` (perl warns, of `-0.5`
too), and a repeated string may not pass 2^31 - 1 characters
(`repeated string too long`: perl would build it if the machine
could). **`(...) x N` as the whole argument of `say` or `print` is
refused**, through brackets and unary plus: there perl repeats a list,
not a string, which prints the same and costs it a value each, so a
count the string would bear stops perl for lack of memory (T101,
found by the review). Lists are step 9's to bring. After a value a dot is the operator whatever follows it, as
in perl: `1 .5` is `15` and `"a".5` is `a5` (T90); hard against a
number it stays refused (D38). `print` is `say` without the newline:
one argument, a statement, and the rules `say` has for brackets (T25,
T76). T76's rule is now perl's own, by the text of the line: after
`say`, one space and a bracket, the brackets must close on that line
counted as characters, one in a string too, with `;` after them
(T100, found by the review). The lexer knows whether a value or an operator comes next from
the token before; D29 had the parser tell it, and will again when `/`
can begin a pattern.

**D45. In `+`, `-` and `*`, a whole number of 2^53 or more that a
double holds exactly faults unless the other operand is an Int.**
*(User: accepted as recommended, 2026-11-24; step 3, Q7. It amends
D35.)* D35 has two integral operands added, subtracted and multiplied
as whole numbers. perl has a shortcut in front of that rule: when
both operands carry a float it works in floats, and an Int that has
been used as a float carries one from then on, if a double holds it
exactly. `my $x = 10000000000000000; say $x + 1.0;` prints
`10000000000000001`, and `1e+16` once `$x` has been divided (T92).
The review of step 2 found it, where step 2's own search of pasts had
missed it. The two answers always print differently, so the only
sound rule is a fault, `an integer this large with a whole float or a
string has two answers in perl`, when one operand is such a number
(10^16, 2^60, a nanosecond clock that happens to be even enough) and
the other is integral and not an Int: a whole Num, or a string. With
another Int perl works on integers whatever came before, and nothing
changes; with a Num that isn't whole it works on floats whatever came
before. A number of that size that a double doesn't hold exactly
(2^53 + 1, 2^63 - 1) is untouched. Rejected: leaving D35 until step 5
brings variables (the rule would then change under programs already
written against it).

**D47. A boolean is a kind of its own, and as a number or a string it
is what perl makes of it, in silence.** *(User: accepted as
recommended, 2026-11-25; step 4, Q1.)* `true` and `false` are values,
and so is what a comparison, `!`, `not`, `xor` and `defined` give. As
a number a boolean is the Int 1 or 0; as a string, `"1"` or the empty
string; `say 1 == 2;` prints an empty line. It is not the empty
string: `"" == 0` is a fault (perl warns) and `false == 0` is true.
D15 has it that what perl does in silence stays, and `$count += $x >
3` is ordinary Perl. `docs/briefs/step4-comparisons.py` holds "the Int
1 or 0" to perl in arithmetic beside every other operand under every
past: 2,400 operations, no value perl doesn't give, so a boolean needs
none of D45's care. Rejected: a boolean that is only for testing, and
faults as a number or a string (a typed language's rule; `say $a ==
$b` stops).

**D48. `undef` is written bare only where perl can't take what follows
for its argument; an undef where a number or a string is wanted
faults.** *(User: accepted as recommended, 2026-11-25; step 4, Q2.)*
To perl `undef` is an operator with an argument, the thing to make
undefined, and it takes what follows for one whenever it can: `undef *
2` is undef of a glob called `2`, in silence, and `undef + 1`, `undef
< 1` and `undef x 3` don't compile (T105). So bare `undef` may be
followed by `)`, `,`, `;`, `?`, `:` or a logical operator (`//`, `||`,
`&&`, `and`, `or`, `xor`), and by nothing else; before anything else
it is refused, with a message that says to write `(undef)`.
`undef(...)` is the operator on a variable, cut already. An undef
where a number or a string is wanted is a fault (D15: perl warns),
`say undef` included: `undef where a number is wanted`, `undef where a
string is wanted`. What takes an undef: `defined`, the tests of truth
(`!`, `not`, `&&`, `||`, `and`, `or`, `xor`, `? :`), `//`, and
`length`, which gives undef for one, as perl does. Rejected: always in
brackets (one rule, and `$x // undef` needs brackets perl doesn't ask
for).

**D49. The comparisons, truth, and what the logical operators give are
perl's.** *(User: accepted, 2026-11-25; step 4, Q3 and what the
proposal had with nothing to choose.)* `== != < <= > >=` and `<=>`
make both operands numbers (D40) and ask D35's one question: both
integral, the whole numbers are compared exactly; otherwise the
doubles are, so `9007199254740993 == 2 ** 53` is true (T39). `<=>` is
the Int -1, 0 or 1. `step4-comparisons.py` asked perl for 57,376
comparisons under 25 pairs of pasts each: where the rule doesn't fault
for D40's reasons, perl has one answer and it is the rule's. (perl
marks a number as carrying a float only when the float is exactly the
number.) `eq ne lt le gt ge` and `cmp` make both operands strings, a
number being what `say` prints for it, and compare them character by
character, with no locale: `10 lt 9` is true, and `0.1 + 0.2 eq 0.3`
is true where `==` is false. False is undef, `false`, a number that is
zero, the empty string and the string `"0"`; `"0.0"` and `"00"` are
true. `!`, `not` and `xor` give booleans. **`&&`, `||`, `//`, `and`
and `or` give one of their operands**, not a boolean (`2 || 3` is 2,
`0 && 1` is 0), and don't work the right one out unless it is needed;
`? :` works out one branch. Later (not in the language): `^^`, `~~`,
the bit operators.

**D50. Two comparisons of one row with no brackets between them are
refused.** *(User: accepted as recommended, 2026-11-25; step 4, Q4.)*
Since 5.32 perl chains them: `1 < 5 < 3` is `1 < 5 && 5 < 3`, and `1
!= 1 == 0` is `(1 != 1) && (1 == 0)`, false, where reading from the
left gives true (T108); `<=>` and `cmp` don't chain and don't compile
in one (T51). `1 < 2 == 1` is two rows and is fine. **And an
unbracketed `!` on the left of a comparison is refused**, `!$x ==
$y`: it is `(!$x) == $y`, and perl 5.42 warns of a precedence problem
as it compiles, unless it has folded the `!` away (T115, found by the
review of this step). Rejected for now:
chaining as perl does (it reads well, `0 <= $i < $n`, and needs the
rule that the middle operand is worked out once); a later step can
take it without breaking a program this accepts.

**D51. The word operators: none after `say`'s argument, none bare in a
list of arguments, and nothing that binds tighter after `not (...)`.**
*(User: accepted as recommended, 2026-11-25; step 4, Q5.)* `and`, `or`
and `xor` bind more loosely than `say` does: `say 0 or 2;` is `(say 0)
or 2`, and `say true and false;` prints `1` without a word from perl
(T106). So one after `say`'s argument is refused, and inside brackets,
`say(0 or 2)`, it is the argument's; `... or die` comes with `die`
(step 15). They bind more loosely than the comma too, and `not` takes
a list: in `substr("abc", not 0, 1)` it takes `0, 1`. So in a list of
arguments a word operator stands in brackets or not at all. And a
bracket straight after `not` is all `not` takes, to perl: `not (0) ||
1` is `(not 0) || 1`, which is 1, where `not 0 || 1` is false (T107).
There an operator that binds tighter than `not` is refused after the
closing bracket, as T25 refuses one after `say (...)`; `not ($a ==
$b)` is fine. Rejected: perl's reading of `not (...)`, which is also
what D41 does for `length ("ab") . "c"` (consistent, and a known trap
kept).

**D52. `++` and `--`, by what the variable holds.** *(User: accepted
as recommended, 2026-11-25; step 5, Q1.)* An undef becomes 1 or -1
(and `$x++` is worth 0, `$x--` an undef, as in perl: T43). A boolean
becomes the Int one more or less. An Int steps by one, or `integer
overflow`. A Num: `++` is what `$x + 1` is (D35), the Int when the
Num is integral and otherwise the Num; `--` is the Num one less,
always, because perl subtracts as a float unless the Num has been
used as an integer, and it faults when the Num is integral and the
answer reaches 2^53 in size, where the two part (T93); either faults
where perl warns `Lost precision`, which is by where the Num is and
not by whether the step is lost: `++` from 2^53 up and below -2^53,
`--` above 2^53 and from -2^53 down (T130; as first built it faulted
only when one more was the same float, and the review found 2^53 +
2). A
string that is a number (D40) becomes the Num one more or less,
whatever kind of number it is: perl steps a fresh string of digits as
text (`"12"` to the string `"13"`) and one that has been used as a
number as an integer. It faults if the number is whole and it or the
answer reaches 2^53, and for `++` if the string is digits that begin
with a zero, `"009"`, which is `"010"` or 10 by its past (T113). Any
other string faults: perl's string increment (`"aa"` to `"ab"`) is
cut, and so is the -1 that `--` makes of `"ab"` in silence (T44).
`docs/briefs/step5-increments.py` holds the table to perl on 456
cases under seven pasts each. Rejected: `++` and `--` on an Int, a
Num or an undef only (two rows fewer, and `"12"` stops being a number
in one place).

**D53. A `=` whose right side has no variable in it is refused
wherever its value is tested for truth.** *(User: accepted as
recommended, 2026-11-25; step 5, Q2.)* `if ($x = 5)` is nearly always
a slip for `==`, and perl warns `Found = in conditional` when the
right side is a constant, after folding what it can (T112). Tested
for truth: the condition of an `if`, `elsif` or `unless`, block or
modifier; the test of `? :`; the left of `&&`, `||`, `//`, `and`,
`or`; and what those hand a test down to (the right of one of those
operators, and the branches of a `? :`, when the whole is tested).
That is every case perl warns of and some it doesn't, with no
constant folder. `if ($x = $y)` and `if ($x += 1)` are fine, as they
are to perl. *Two things were added after the build, both where perl
warns and the rule as built didn't refuse:* a test is handed down
through `!`, `not` and a unary plus (perl takes the `!` of a
condition away and tests the other way); and "no variable" means
none that perl can't fold away, so `$x = 0 && $y` and `$x = "p" . (1
|| $y)` are constants (the review of step 5; T112). Rejected: refusing every `=` as a condition (`if (my $m
= f())` would be lost for good).

**D54. `unless` takes no `else` and no `elsif`.** *(User: accepted as
recommended, 2026-11-25; step 5, Q3.)* perl allows both. With an
`else` it is an `if` written backwards. `unless (...) { }` alone, and
`... unless COND;`, are in.

**D55. A name is ASCII, and `$a` and `$b` are not names.** *(User:
accepted as recommended, 2026-11-25; step 5, Q4.)* A letter or `_`,
then letters, digits and `_`. Names past ASCII are Later (they were In
at this step): perl's rule for them is Unicode's with exceptions of
its own. `my $a` is allowed by perl, and breaks `sort { $a <=> $b }`
in its scope: refused here, with `$_` and every other special
variable until a step brings each. A variable is written `$name` and
no other way: `${name}` warns in perl, and `$ name` works. A name is
251 characters at most, which is where perl stops (T126).

**D56. What a variable, an assignment and a statement are.** *(User:
seen with the proposal, 2026-11-25; step 5, Q5: nothing to choose.)*
`my $x;` and `my $x = EXPR;` declare one variable, undef until given
a value, visible from the next statement to the end of its block; a
second `my` of a name in one scope is refused (perl warns), and so is
a use with no `my` in sight (perl doesn't compile it). A `my` may
also stand in the condition of an `if`, and is then visible in the
blocks of that `if` and no further. Not under a modifier, and not in
an operand that may not be worked out (D21, T30). **An assignment's
left side is a variable**: perl takes `($x = 5) = 7` and `(1 ? $x :
$y) = 8`, and D17 has values flowing, not places. `$x OP= E` is `$x =
$x OP E` (held to perl on 7,524 operations); an undef on the left is
0 for `+=` and `-=` and the empty string for `.=`, as in perl, and a
fault for `*= /= %= **= x=`, where perl warns. **Which expressions
are the variable itself**, read when the operator that uses them runs
(D14): `$x`, `($x)`, `+$x`, `my $x`, an assignment, `++$x`, and
whichever operand `||`, `&&`, `//`, `and`, `or` and `? :` give
(T110). `$x++`, `-$x` and everything else are values. **A statement**
is `say`, `print`, a `my`, an assignment, a `++` or `--`, a block or
an `if`; an expression that only has a value is refused (perl warns).
And **after `say` or `print`, a variable followed by a blank and
something that could begin a value is refused**, by perl's own list:
perl takes the variable for a file handle, and dies (T26, T111).
*The review of step 5* added three refusals of the same kind, each
where perl warns or doesn't compile: the file-handle guess is made
after `substr(` and `index(` too, which are list operators to perl
(T125); `$x =- $y`, a sign hard after `=` with a blank after it,
warns `Reversed -= operator` (T127); and `say ("a")` with its `if` on
the next line warns as T76's does (T128).
*Building it* added nothing to choose and four things to say. A
statement is **one** assignment: `$x = 1 and $y = 2;` is two joined,
to perl, which also warns of the first (`Found = in conditional`), and
is refused. An **empty bare block**, `{ }`, is an anonymous hash to
perl and a statement that only has a value (T116): refused; an empty
block of an `if` is fine. `$x = undef if $y;` is taken: a modifier is
not undef's argument. And a **fault in the test of a modifier** names
the line its statement starts on, as perl's warning does, not the
line of the `if` (T118).

**D57. In a concatenation, a later piece may not change a variable an
earlier piece reads.** *(User: a default taken building step 5, as
the safe side of a difference from perl, and accepted as recommended
when he saw it, 2026-11-25.)* perl compiles a row of dots into one operation
that reads every piece when it runs, so `my $x = 3; say $x . "a" .
($x = 5);` is `5a5`, where the first dot on its own would have made
`3a` before the assignment ran (T117). D14's late reads don't cover
it: `$x . "a"` is a value everywhere else. How far a row reaches
turns on what perl folds away first (`(1 ? $x . "" : 0) . ($x = 5)`
is a row, and `55`), on brackets (none stop it) and on its length.
So the pieces of a concatenation are found through brackets, a unary
plus, both sides of `||` `&&` `//` `or` `and`, and all three parts of
`? :`; the left side of `.=` is the first piece; and a piece that
assigns to or steps a variable which any piece before it reads is
refused, with a message that says to make the change a statement of
its own. It refuses more than it must (`$x . ++$x` is `44` both ways,
and `length($x) . ($x = 5)` reads a value), because the exact rule is
perl's optimiser. A change in an *earlier* piece is fine and is what
it looks like: `($x = 5) . $x`, `$x++ . $x`. *The review of step 5
added one refusal to this, for the same optimisation:* `$t .= ($u =
$x . $z);` never assigns `$u` in perl 5.42, which makes one operation
of the `.=` and the dot and loses the `=` between them (T129). A
`.=` whose right side, behind brackets, a unary plus and whatever
gives one operand or the other, is a plain assignment of a
concatenation is refused. This one is a fault in perl and not a rule
of it, and a perl that mends it will make the refusal needless.
Rejected: joining a row
as perl does, in the generated C (it would need perl's folding rules
to know what a row is, and step 16's interpolation will meet the same
thing and can decide it once); leaving it, which is WRONG.

**D58. `do BLOCK while COND` is left out.** *(User: accepted as
recommended, 2026-11-25; step 6, Q1.)* To perl it is not a loop: it
is `do BLOCK`, an expression, under a modifier that perl special-cases
to test afterwards (T64). So a `last` or `next` in its block leaves
the loop round the `do`, in silence, or dies with none round it.
`do BLOCK` has a value and a context of its own (D18) and belongs to
the step that takes it; until then the loop is `while (1) { ...; last
unless COND; }`. Rejected: taking it now as a loop form of its own,
with `last` and `next` refused inside its block.

**D59. A `last` or `next` with no label is refused when the nearest
thing round it that perl counts as a loop is a bare block.** *(User:
accepted as recommended, 2026-11-25; step 6, Q2. It reverses the
plan's reading of T32.)* To perl a bare block is a loop that runs
once, so `while (...) { { last; } say "here"; }` never leaves the
`while`, and perl says nothing. An `if`'s block is no loop, and
`last` goes through it. Here a bare block is a scope and nothing
else: the unlabelled `last` is refused, with a message that says
which braces it would leave, and `W: while (...) { { last W; } }`
says what was meant, to perl as well. Rejected: as perl, which keeps
the idiom of a block one can jump out of; it accepts strictly more
programs, so this can be reversed without breaking one.

**D60. A comma in a C-style `for`, in its first and third parts
only.** *(User: accepted as recommended, 2026-11-25; step 6, Q3.)*
`for (my $i = 0, my $j = 9; $i < $j; $i++, $j--)`. The comma joins
what could each be a statement: assignments and steps, and in the
first part a `my`. Not in the test, where perl tests the last part
alone and warns that the others are useless (T122). The comma
operator is nowhere else in the language. Rejected: no comma, one
expression to a part.

**D61. A label is on a loop, in capitals, and is checked as the
program compiles.** *(User: accepted as recommended, 2026-11-25; step
6, Q4.)* `NAME:` before a `while`, an `until` or a C-style `for`, one
to a loop; a capital letter, then capitals, digits and `_`; hard
against its colon. `last NAME` and `next NAME` must name a loop that
is round them, or the program is refused; of two loops with one name
the inner is meant, as in perl. perl takes a label on any statement,
in any case, with a blank before the colon, and looks the name up
only when the `last` runs: `Label not found`, in the middle of a run
(T121). Not on a bare block (the surface had cut that), an `if`, or
anything else. Rejected: no labels until something needs them, which
D59 does.

**D62. What a loop is.** *(User: seen with the proposal, 2026-11-25;
step 6, Q5: nothing to choose.)* `while (TEST) {...}`, `until (TEST)
{...}`, `for (FIRST; TEST; EACH) {...}` with any part empty and no
TEST true, and `STATEMENT while TEST;` and `until`, which test first.
A test is a test as an `if`'s is (D53). **`last` and `next` are
statements**: alone, with a label, and with an `if` or `unless`
modifier. perl takes them as expressions, `$done and last;`, `$x ?
last : next;`, and takes what follows one for an expression that
names a label, so `last + 1;` dies looking for a loop called `1`
(T120). `... or next` is asked again when `or die` comes (15). **A
`my` in a loop's block or in a `while`'s or `until`'s test is undef
again each time round**, as in perl; in a C-style `for` a `my` is in
FIRST only, where it is one variable for the whole loop; a `my` under
a `while` or `until` modifier is refused, as under `if` (T119).
**`while ()` is refused** (T123). **A fault in a loop's test or its
EACH names the line of its `while`, `until` or `for`**, and under a
modifier the line its statement starts on: perl agrees, but for a
`while`'s test after the first time round, where it names whichever
statement the block ran last (T124). `redo`, `goto` and `continue`
blocks stay cut; `foreach` and a `for` over a list are steps 9 and
10.

**D63. The collector's knobs are three environment variables that
every compiled program reads as it starts.** *(User: accepted as
recommended, 2026-11-25; step 7, Q1.)* `CURLY_GC_STRESS=N`: a
collection at every Nth allocation. `CURLY_GC_POISON=1`: a collected
string's memory is never handed out again. `CURLY_HEAP_CAP=BYTES`:
`out of memory` when more would be held. Each is a whole number in
digits, and 0 or unset is off; anything else stops the program
before it starts, with a message and exit status 2. The binary that
is tested is the binary that ships, and one build runs every way.
They are part of what a program is: anyone can slow one with the
first and stop one with the third, from outside; none changes what
it prints short of `out of memory`. Rejected: flags to `curlyc`,
baked in (the suite compiles again for each setting, and tests
another binary than ships); a test build of the runtime only (the
shipped collector is then code no test has run).

**D64. `t/run.sh` sets stress 1 and poison for every golden test.**
*(User: accepted as recommended, 2026-11-25; step 7, Q2.)* A test
finds a missed root only if a collection falls between an allocation
and a use, and under the ordinary policy a small test never collects.
A test about the cap or the ordinary policy says so in its `# env:`
header, and a test that grows slow from step 9, when a collection
walks every live value, raises its own interval there: the default
stays 1, because what is caught falls fast with the interval. The
knobs are said in one file, `t/knobs.sh`, for every place a test's
binary runs. Rejected: `make test` plain and a `make stress` beside
`make sanitize` (faster, and it will be skipped).

**D65. The language has no cap on memory of its own; every test has
one.** *(User: accepted as recommended, 2026-11-25; step 7, Q3.)*
256 MB, set with the other knobs, so a test that runs away faults in
a second and takes nothing with it. The cap counts what is held: the
living and, under poison, the dead that are kept. Rejected: a default
cap in the runtime (one more way a correct program stops); none
anywhere unless a test asks.

**D66. What the collector is, under D26.** *(User: seen with the
proposal, 2026-11-25; step 7, Q4: nothing to choose.)* **One rule: a
value the program can still use is in a slot whenever a collection
can happen, and one can happen only inside an allocation.** Every
variable and temporary of a function is a slot of one frame, linked
from the context; a variable's slot is its depth among the variables
in scope. A runtime function allocates at most once, as the last
thing it does, or holds what it has made in a frame of its own. A
number as a string never allocates: it is a scratch string on the C
stack for as long as the operation runs, and never a function's
result. **Precise is about what a slot holds**, not whether it will
be used: a string stays until its slot, a temporary's too, is given
something else or its function returns. **With no knob set**, a
collection runs when the bytes allocated since the last pass the
larger of 1 MB and what was live after it. **`out of memory` is a
fault** like any other. **A string used after it was collected is an
`internal:` error**, exit status 2: a bug in the compiler or the
runtime, never the program's. No finalisers. Left for their steps:
marking through a value that holds values, and a mark stack (9, 13);
a variable that outlives its frame (14); unwinding frames at a caught
`die` (15); a heap for each context (29).

**D67. Nothing happens at 100 calls deep. `no warnings 'recursion';`
is accepted, and is what keeps perl as quiet.** *(User, 2026-11-25;
step 8, Q1: "I do not want it to fault at 100 levels of recursion, I
want to support much deeper levels than that without warning. That
warning in Perl is old and from the days when subroutine recursion
was really slow." And before it: "lets add `no warnings 'recursion'`
to the perl 5.42 prelude". The builder first read the earlier answer
as the recommendation, a fault at 100 without the line, and was put
right.)* perl warns `Deep recursion on subroutine` when one sub has
100 calls of itself open at once, and carries on (T142). The language
does not fault there and says nothing: this is D15's one standing
exception, a run-time warning of perl's that is not a fault, because
the warning is about a cost perl no longer has and not about a
program that is wrong. The line `no warnings 'recursion';` joins
D16's list: after `use v5.42;`, with the other pragmas, before the
first statement, and nowhere else. It changes nothing here. Under
perl it silences that warning for the whole file, so a program that
carries it prints the same and is as quiet under both, and the
oracle check keeps its rule that perl's stderr is empty (D10): a test
that goes 100 deep carries the line, and one that doesn't is rejected
by the check as any test perl warns of is. A program without the
line that goes deep runs here as it does under perl, with perl's
warning the only difference, on stderr, which D12 doesn't count. The
only limit on depth is D68's. Rejected: a fault at the 100th open
call unless the program has the line (the recommendation: D15 with
no exception, at the cost of a fault for a warning nobody heeds); a
fault at 100 always; the oracle check forgiving that one warning
without the line (a hole in the one check that holds the suite to
perl); perl's rule in full, that the pragma covers the calls written
in its scope (a line at the top is the whole file).

**D68. Past a limit the implementation sets, recursion is a fault,
and the limit is not part of the language.** *(User, 2026-11-25; step
8, Q2: "ok, lets stick with what we are doing now. We can revisit
later as needed." And before it: "I would like to avoid being too tied to the C-stack, but this
is perhaps something to discuss later when we talk about concurrency
... I want to avoid boxing ourselves in such that we can't fix it
later." The number is the builder's default.)* perl keeps its calls on the heap and has no limit; a
compiled sub here is a C function, and the C stack ends. Today the
frames that are open may hold 4 MB, counted as 16 bytes a slot and
1 KB a call, which is more than a call takes under any build measured
(`briefs/step8-stack.c`), so the count runs out with half of an 8 MB
stack left: about 3,800 calls deep for a small sub. Past it,
`recursion too deep`. **What keeps this open for step 29**: the
language promises only that there is a limit and that reaching it is
a fault, so a higher limit, or none, changes no program that ran; no
test but the limit's own two knows the number; the count is of
frames' bytes, kept in the context, and not of the C stack's
addresses, so it means the same wherever frames come to live; the
generated C reaches a slot only as `f[n]` and a frame only through
`rt_enter` and `rt_leave`, so where slots are kept is the runtime's
business; and the runtime never calls generated code (step 10's
`sort` with a block is the first thing that will want to, and has to
say how). **What does tie it**: a sub is a C function and a call is
a C call (D3, D31). Being clean of the C stack between statements,
as perl is, is another code generator, and concurrency (step 29) is
where that is decided. Rejected for now: the body run on a stack the
runtime makes (about 60,000 deep; a thread or a hand-made stack on
two systems, which step 29 will choose anyway); frames on the heap
and no C recursion (not D31's C).

**D69. D57, through a call.** *(User: accepted as recommended,
2026-11-25; step 8, Q3.)* A concatenation is refused when a later
piece calls a sub that can assign or step a variable an earlier piece
reads, "can" worked out over the whole program: the sub's own body
and defaults, and those of every sub it calls. perl joins a row of
dots as one operation and reads each piece late, so `$x . "-" . ch()`
is `b-c` when `ch` sets `$x` to `b` (T132). Only a file variable can
be changed by a call. Step 14's code references will have to say "any
sub" where they can't tell. Rejected: refusing wherever an earlier
piece reads a file variable that any sub assigns and a later piece
calls anything (no walk over the calls, and it refuses `$count . ": "
. name($k)` in any program with a sub that counts); joining a row as
perl does (D57).

**D70. A sub that ends in `say` or `print` is worth `true`, as in
perl.** *(User, 2026-11-25; step 8, Q4: "The return value of say is
documented to be `true` I believe, which would print `1`. If this is
a problem, then do what you recommend." It is not a problem, so the
recommendation, no value, is what was turned down.)* perl's `say` and
`print` return the boolean true (`is_bool` says so), and a sub whose
last statement is one returns it. Here that is the one place either
has a value: they stay statements everywhere else, `my $x = say 1;`
is still refused. Under a modifier, `say "hi" if $c;`, the last
statement is an `if`, and the sub has no value (D18). perl's `say`
returns false when the write fails; the runtime doesn't look, and a
closed or failing stdout is outside what a program here can arrange
(step 21 meets it). Rejected: no value, like a sub that ends in an
`if` (a fault where perl has a plain answer, and D2 prefers the
answer).

**D71. A sub that returns nothing faults where perl wants a list,
until step 10.** *(Retired at step 9 by D79: there are lists, and it
is no value in one.)* *(User: accepted as recommended, 2026-11-25; step 8,
Q5.)* `return;` and an empty body give undef to a scalar call, as in
perl. To a list they give no values, so `g(f())` calls `g` with no
arguments and `say f();` prints an empty line (T133); there are no
lists yet, so that is a fault, `f returned nothing where a list is
wanted`, one of D15's list of faults where perl is silent. Step 10
brings list returns and can agree. Rejected: an argument list whose
length is known only as it runs, now, for this one case.

**D72. What a sub is.** *(User: seen with the proposal, 2026-11-25;
step 8: nothing to choose.)* `sub NAME(PARAMETERS) { ... }` at the top
level, before or after its calls; a signature always *(or none: D105)*. A parameter is
`$name`, `$name = EXPR`, `$name //= EXPR`, `$name ||= EXPR`, or a
placeholder, required ones first; a copy (D17); a default is worked
out at each call that needs it, left to right, and resolved before
its own parameter exists (T138). **A call** is `NAME(ARGUMENTS)`, an
expression and a statement; an argument that is a variable is read
when the sub is entered (D14, T1), and what a sub returns is a copy.
**A wrong number of arguments is a fault** (D13), after every
argument has run. **`return` is a statement**: alone or with an
expression, with an `if` or `unless` modifier, in a sub (T139). **A
sub's value** without a `return` is its last statement's when that is
an expression, and a value alone is a statement in that one place
(T140); D70 has `say`; any other ending has none, and using it
faults (D18). **Context** is perl's three, passed on by `return
f()`, a last statement `f()`, the arms of `? :` and the right of
`||`, `&&` and `//`. **A file variable has a slot of its own, undef
as the program starts, and its `my` stores nothing** (T134); a sub
may name those declared at the top level before it. **A sub's name**
is ASCII, at most 251 characters, not a word of perl's (D21), not one
perl calls by itself (`BEGIN`, `AUTOLOAD`, `import` and the rest),
not `v` and digits (T136), and not used twice; a call of a sub the
program doesn't have is refused. **Refused besides**: a minus hard
against a one-letter name (T135); a blank between a call's name and
its bracket after `say` or `print` (T136); two commas together
(T137); a parameter named `$a`, `$b` or `$_`, or named twice, and a
`my` in the body of a parameter's name (T141); a sub in a block, a
loop or a sub (T31). **A fault's line** is the statement's (D34),
the caller's again after a call returns.

**D73. What the review of step 8 changed.** *(User: a default of the
builder's, 2026-11-25, each on the safe side of a difference from
perl that the review found, T143 to T148; confirmed when he saw it,
"D73 and D74 are fine".)* **A sub is handed
where its arguments are, and copies each as its parameter's turn
comes**, a default running in between: perl's order, so `f(undef,
$g)` with a `//=` default that changes `$g` gives the second
parameter the new `$g` (T144). The arguments stay in the caller's
slots until then, which is what keeps them from the collector.
**`(...) x N` is refused as an argument, in a `return` and as a last
statement**, through brackets, a unary plus, `? :` and `|| && //`,
as it is for `say` (T101, T143): it is a list there, and step 10 can
agree. **A last statement with a modifier has no value**, as an `if`
has none (D18, T145), and a value alone with a modifier is refused.
**Context goes down through brackets, a unary plus, both arms of `?
:` and the right of `|| && // and or`** (T146); `xor`, `!`, `not` and
the left of every operator are scalar. A call that is a statement, a
`for`'s first or third part, or under a modifier is void; a test is
scalar. **Nothing is skipped under void** (T148). **After `say` or
`print`, behind any opening brackets, a call that comes first has its
bracket touching its name** (T136). **A sub's name is not `v`, a
digit, and digits or underscores**, and the table of perl's names is
perl's own keyword list, whole, with a check that each word of it is
refused (T28). **A minus hard against one letter that is not followed
by another is refused by the lexer**, wherever it stands (T135).
**`my $x += 10;` at the top level is the operator on what the
variable holds** (T147), as T134. Rejected: refusing a `//=` or `||=`
default that calls a sub when a parameter follows (agreeing costs a
calling convention and nothing else); agreeing with T145 (the test's
own value when it fails: T19, decided the other way in D18).

**D74. What building step 8 settled.** *(User: defaults of the
builder's, 2026-11-25, confirmed when he saw them, "D73 and D74 are
fine".)* **A call may be a part of
a `for`**, `for (init(); $n < 8; step())`, void as perl has it: D60
refused a part that only has a value, and a call is something done.
**`$x .= set();` is refused when `set` can change `$x`**: D69 through
D57's rule that the left of `.=` is the first piece of a row, though
here the straight-line C would have agreed with perl (`b3`). **The
words of the faults**: `too few arguments for f: got 1, expected 2`,
with `at least` and `at most` where perl has them; `f has no value: it
does not end in a return or an expression`; `f returned nothing where
a list is wanted`; `recursion too deep`. **Their lines**: a wrong
number of arguments and `recursion too deep` name the caller's
statement; a sub with no value, its last statement; `return;` to a
list, the `return`; an empty body, the `sub`; a fault in a default,
the line its parameter is on. **A sub's name is refused where the sub
is written**, not at the first call of it. **A program given less
than 8 MB of stack stops before it starts**, with a message and exit
status 2, as a bad knob does (D63): the limit on depth is counted
(D68), and the count assumes that much. Rejected: letting `$x .=
set()` through (one more shape of row to reason about, for a program
that is hard to read either way).

**D75. The last statement of a block may leave its semicolon out.**
*(User, 2026-11-25, on seeing that step 8's one-line subs were
refused: "Allow the last statement in a block to omit the
semicolon".)* `sub double($x) { $x * 2 }` and `if ($ok) { say "yes"
}` are how Perl is written, and perl takes both. Step 5 had every
statement end in one, the last in a block too, as a default nobody
had numbered. A block is a sub's, a loop's, an `if`'s or a bare one;
the last statement of the *file* still ends in its semicolon, which
is the smallest change that was asked for, though perl takes that
too. `;;` is still refused. Evidence: with the semicolon before
every closing brace taken out of every `same` test that has a block
(31 tests, 5,505 semicolons, `briefs/step8-semicolons.py`), perl
compiles each in silence and prints the same, and so does the
compiler. Rejected: the rule as it was.

**D76. A list is a row of values, copied as it is built; a later part
of an expression or a list may not change what an earlier part
names.** *(User: accepted as recommended, 2026-11-25; step 9, Q1, as
its adversarial review widened it.)* perl's lists are rows of the
containers themselves, so a change made after a list was begun shows
through it: `my @b = ($x, bump());` has the `$x` that `bump` left,
`$a[0] + chg()` what `chg` stored, `(@a, chg())` the stored element
(T149, T157). Past a store perl's own answer stops being a rule:
`$a[1] * splice(@a, 0, 1)` is 2, and one shape reads a value that
was freed. So here an element, a slice, an array and `$#a` are read
where they stand, a scalar variable that is an item of a list is
copied into it, and **the program is refused when a part worked out
later can change one of them**: by an assignment, a step, a store to
an element, a change of an array's size, itself or through a sub it
calls, worked out over the whole program as D69 is. "Later" is the
other operand, a later item or argument, a default of the sub being
called, an index of an assignment's target, a later piece of a row
of dots. One message, which says to take the value into a `my`
first. What is still agreed with, because the generated C keeps the
place and not the value: a scalar variable as an operand (D14) and
as an argument of a call (D73). Rejected: an element as a place read
late, with the array pinned against a change of size until the
operator has run (more of perl kept, a pin in the runtime, and
nothing for the scalar in a list); reading early and refusing
nothing (`$a[0] + ($a[0] = 10)` is 11 where perl has 20).

**D77. `for my $x ($p, $q)` walks copies, and is refused when the
loop can change a scalar its list names.** *(User: accepted as
recommended, 2026-11-25; step 9, Q2, as its review widened it.)* perl
walks the variables themselves (T13), and an array can be frozen
where a scalar can't. The refusal is of a loop whose block, or a sub
the block calls, can assign or step a scalar variable named anywhere
in the loop's list, whatever it stands in there (`substr($s, 0, 1)`
is `$s` to perl's `foreach`: T162). Rejected: refusing every scalar
named in the list; leaving it refused.

**D78. A list assignment is a statement.** *(User: accepted as
recommended, 2026-11-25; step 9, Q3.)* `if ((my @r = f()))`, `my $n =
(my ($p, $q) = @a);` and `my $c = () = LIST;` are the count of the
right side in perl (T151), and refused here; `my @r = f(); if (@r)`
says it. As a sub's last statement it has no value, like an `if`
(D18): perl gives the count to a scalar and the targets to a list
(T168). Rejected: the count, as perl has it (one more thing an
assignment can be).

**D79. A sub that returns nothing is no value in a list.** *(User:
accepted as recommended, 2026-11-25; step 9, Q4. Retires D71's
fault.)* `my @c = none();` is empty, `(1, none(), 2)` is two values,
`g(none())` calls `g` with nothing, `say none();` prints an empty
line: as perl has them. D71 made these a fault for want of lists.
Where one value is wanted it is undef, as before. Step 10 widens
"one value or none" to any number.

**D80. What an array and a list are.** *(User: seen with the proposal
and its review, 2026-11-25; step 9: nothing to choose.)* **An array**,
`@a`, is a variable of its own name (`@x` and `$x` are two), and
assigning one copies it. **A list** flattens. **An element**,
`$a[I]`: I a whole number by `substr`'s rule; a read past either end
is undef and makes nothing; a store past the end makes the array
longer; before the start it is a fault. **The order**, which is
perl's (T158, T159, T163): `$a[I] = V` works out V's calls, then I,
then reads V and stores; `$a[I] OP= V`, a step, `||=` and its kin
work out I, make the target (the array grows to hold it, or it is
the fault), then V; a list assignment works out its right side, then
every target's index, then stores; a list slice works out its
indexes before its list. **Where one value is wanted** an array is
its count (T21, T150), `(LIST)[N]` that element, and a slice, a
range, a comma list, `splice` and a list assignment are refused
(T151, T68). **`pop` and `shift`** take brackets unless the array
ends the expression, and always name an array (T152); `push` and
`unshift` need a value to add; `splice` has brackets, and its offset
and length go by the index's rule (T165). **A range** is whole
numbers, each end cut toward zero; a string or an undef end is a
fault (T154). **A slice of an empty list is empty** in a list
(T164). **`foreach`**: the block once for each value of a copy of
the list, `$x` read-only, and **every array named anywhere in the
list frozen** until the loop is left by any way (D17, T162): a store
to an element or a change of size, from anywhere, is the fault `an
array was changed while a foreach is over it`. A range freezes
nothing, so `for my $i (0 .. $#a) { $a[$i] *= 2 }` is how an array
is changed in a loop. A `foreach` over one range counts and builds
nothing, and faults where perl's does, on an end below -2^63 + 513
(T166). An element or a slice past either end in a `foreach`'s
list, and a slice past either end in a call's arguments, is a fault
(T161: perl makes the elements). **A file's array** has a slot of its
own, empty as the program starts, and its `my` stores nothing
(T156). **Refused besides**: `@a[one index]` (T167); `defined` and
`length` of an array, a comma after an assignment's right side, `[`
after a call's own brackets, `$a[0][0]`, `my ($x, $x)`, an array
among a list assignment's targets that is not the last (T168); `for
my $x ()` (T155); and, until their steps, a slice on the left of
`=`, `$#a = N`, `exists` and `delete` of an element, `for my ($i,
$x)`, a `for` with no `my`, `return` of a list, `@rest` in a
signature, `@a` in a string. **Built as two sub-steps** (Q5): 9a is
arrays, lists, elements, the builtins and D76; 9b is `foreach`,
ranges, the freeze and D77.

**D81. What building step 9 settled.** *(User: defaults of the
builder's, 2026-11-25, confirmed when he saw them: "D81 is
confirmed".)* **D77
holds for the end of a range too**: `for my $i (1 .. $n) { $n-- }`
is refused, though perl fixes a range's ends as the loop starts and
would have agreed (T172). D77's words are "named anywhere in the
loop's list, whatever it stands in", and one rule with no exceptions
is the cheaper; the cost is a `my $end = $n;`. Rejected for now: an
exception for a range's ends, which is sound and can be added.
**`foreach` is the loop over a list alone**: `foreach (FIRST; TEST;
EACH)` is refused, where to perl the two words are one (T122, T171).
**`for $x (LIST)` with no `my` is refused** (T14, T171: perl lends
the variable to the loop and gives it back). **A string that is no
number as a literal index, `$a['x']`, is refused** as the program
compiles, where perl warns as it compiles; through a variable it is
the fault. **Where perl would make an element in a `foreach`'s
list** (T169) is every place D80's fault is: the item itself, a
branch of `? :`, the right of `|| && //`, a list repeated, a unary
plus; the left of `||` and an operand of anything else is a value,
and undef past the end, as perl has it. **The freeze is by name, and
not by reach**: `for my $i (0 .. $#a)` freezes `@a`, since `$#a`
names it, and the loop that changes an array as it goes takes the
count into a `my` first. **The words of the faults**: `an array was
changed while a foreach is over it`; `an element past the end of the
array in a foreach, where perl would make it`; `a slice past the end
of the array, where perl would make the elements`; `a foreach over a
range that begins or ends this near the smallest integer: perl
refuses it`; and 9a's, `an element before the start of the array`,
`array too long`, `splice past the end of the array`, `splice before
the start of the array`, `a string as the end of a range`. **Their
lines**: a fault in a loop's list names the loop's line. **An array
is 40 bytes and its header**, the freeze's count among them, and an
array given back more often than it was frozen is `internal:`, exit
2: the compiler's mistake, never a program's.

**D82. `sort` makes perl's comparisons, in perl's order: perl's
merge, ported.** *(User: accepted as recommended, 2026-11-25; step
10, Q1: "go with your recommendation, and lets make a note that when
we add a license, we need to account for this.")* The order shows
three ways (T3, T173): an effect in the block, a block that is no
consistent order, and a fault that only some pairs reach; and `$a
<=> $b` itself is not a consistent order where an Int of 2^53 or
more meets a Num (D49). So the runtime has `pp_sort.c`'s merge, runs
found first and then merged, and the tests hold it to perl by a
block that logs every pair it is given. **The licence, to account
for when the repository gets one**: `pp_sort.c` is perl's, "under
the same terms as Perl itself" (the Artistic License or the GPL), a
port of it is a derived work, and the runtime is linked into every
compiled program. The port is kept in a file of its own that says
where it came from, so that it can be found and dealt with whole.
Rejected: a merge of the language's own with the block held to what
can't show (every comparison of a large Int with a Num would have to
fault inside a `sort`, and most blocks be refused).

**D83. The generated code drives a `sort`; the runtime never calls
the block.** *(User: accepted as recommended, 2026-11-25; step 10,
Q2.)* The runtime's merge can stop and be taken up again: it runs to
its next comparison and hands back the two values, the generated C
runs the block where it stands, as it does a loop's, and hands the
answer back. The runtime still calls no generated code (D68), and no
C frame of the runtime's sits between a program and what its block
calls. The cost is a port that is less of a copy of perl's text, and
leans on D82's logged comparisons. Rejected: the block as a C
function the runtime calls, handed its caller's frame.

**D84. Where one value is wanted, `grep` and `map` are their count;
`sort` and `reverse` are refused there.** *(User: accepted as
recommended, 2026-11-25; step 10, Q3.)* `my $n = grep { ... } @a;`
and `if (grep { ... } @a)` are as in perl (T178). perl's `sort`
there is undef with a warning, and its `reverse` joins its arguments
and reverses the characters, which is for the step that has strings
to propose. A `return grep { ... } @a;` reached by a call for one
value is still D18's fault. Rejected: refusing all four.

**D85. `map` and `grep` take a block, and `$_` is always written.**
*(User: accepted as recommended, 2026-11-25; step 10, Q4. Reversed by
D330: `map EXPR, LIST`, and `$_` where perl reads it unwritten.)* `map
EXPR, LIST` and `grep EXPR, LIST` are refused: it is the form where
perl's parser guesses (`map ($_ * 2), (1, 2)` is a `map` of nothing,
T180). A builtin with no argument does not mean `$_`: `grep {
defined($_) } @a`, `say $_ for @a;`. Rejected: the form without a
block; the defaults.

**D86. Step 10 is built as three sub-steps**, each green and
committed. *(User: accepted as recommended, 2026-11-25; step 10,
Q5.)* 10a: list returns, D18's fault, slurpy parameters, `join`,
`reverse`. 10b: `$_`, `for (LIST)`, the `for` modifier, `map`,
`grep`. 10c: `sort`.

**D87. What step 10's review changed.** *(User: defaults of the
builder's, 2026-11-25, on the review's findings, confirmed
2026-11-26: "D87-D89 are confirmed"; none changes D82 to D86.)* **For D76's walk,
`grep`, `sort` and `reverse` name what their list names**, a scalar
counted as an item, and `join`'s separator is the first item of its
list (T185, T186: perl hands the containers on, and reads the
separator late); `map` names nothing. **An undef in an array sorted
in place is a fault** (T187): perl's in-place `@a = sort BLOCK @a`
drops the elements that were never stored, a past of the array's
that is not kept here; rejected, keeping that past through every
route that fills a slot. **D80's fault for an element or a slice
past the end holds in a `sort`'s list** (T188). **A word that is not
perl's own, first after `sort`, is refused** (T189: perl takes a
sub's name for the comparator, and `true` for a string). **`map`,
`grep` and `sort` are written without brackets of their own**
(T190); `join` and `reverse` with or without. **A `sort` of one
value**, with no block or one of the four perl throws away, checks
that value as a comparison would (T190). **`join`'s separator is
made a string always** (T190). **Under a `for` modifier** there is
no `last`, `next`, `return` or second modifier (T191, T192). **A
slurpy parameter is filled at its turn** (T191). **In a `map`,
`grep` or `sort` block**: no `return` at any depth; `last` and
`next` only to a loop inside the block; no `{` first; the last
statement is a value, `or` and `and` and a scalar assignment
included, and a list assignment is refused there (T192, D78).
**T143's refusals end** where a list is wanted. **`map` and `grep`
may be statements.**

**D88. What building step 10 settled (10a, 10b).**
*(User: defaults of the builder's, 2026-11-25, confirmed
2026-11-26.)* **A list after `return` is in brackets**, unless it is
one thing that is a list (T193: perl returns `1, 2` whole). **D18's
fault is raised before anything of the list is worked out**, and a
call for nothing works a list-shaped `return` out as a list.
**`reverse` with nothing to reverse, and a comma after a slurpy
parameter, are refused** (perl takes both). **A slice of a list by a
call that gives a list is refused where one value is wanted** (T193:
perl gives the slice's last). **A block that ends in a `say` or a
`print` is worth `true`**, as a sub that ends so is (D70).
**`$_` can not be declared**: perl refuses `my $_` too (T194).
**`say for LIST;` is refused**, by D85. **A `map` in a loop's list
freezes the arrays its own list names**, by D80's "named anywhere",
though perl's `map` gives copies: the stricter, and one rule. **The
fault's words are the `foreach`'s for every binder**: `an array was
changed while a foreach is over it`. And `f returned a list where
one value is wanted`; `joined string too long`.

**D89. What building `sort` settled (10c).** *(User: defaults of the
builder's, 2026-11-26, confirmed the same day.)* **`sort`
takes no brackets of its own**, as D87 has it, though `sort(@a)`
alone is silent in perl: one rule with `map` and `grep`. **A scalar
first after `sort` is refused**, as a word is (D21: perl takes it for
a sub to compare by); `sort +$x, $y` and a block are the ways round
(T195). **A `sort`'s block ends in an expression**, and not in a
`say`. **Its value is cut toward zero**, as perl cuts it, and is a
fault outside 32 bits, both ends (`a sort block's value is outside
32 bits, where perl wraps it`). **In place** is `@a = sort BLOCK @a`
with brackets round either side or neither, and nothing else: `an
undef in an array sorted in place: perl drops an element that was
never stored`. **`$a` and `$b`** are refused outside a `sort`'s
block and as declarations, by the resolver and the parser; the lexer
takes them. **The port lives in `runtime/sort.c`**, included by
rt.c, with its origin and perl's terms at its head (D82).

**D90. Interpolation is pulled forward, to before the census.**
*(User, 2026-11-26: "Lets pull interpolation forward and lets do it
before the census.")* Step 16 had it, with `q`, `qq`, `qw`, heredocs
and `sprintf`; it is now **step 11a**, alone, and the census is 11b.
The reason: nearly every Perl program anyone writes has a variable in
double quotes, so until it is in the census's probes are refused at
their first string and the census measures little; and the tests of
steps 9 and 10 were written round its absence. What it interpolates
is scalars, arrays and elements, as far as the language has them at
that point (no hashes, no references: steps 12 and 13 widen it), and
which shapes perl has to guess at and are refused (D21) is for 11a's
proposal to say. Step 16 keeps the rest: `q`, `qq`, `qw`, heredocs,
`sprintf`, `printf`, `\U` and its kin, the remaining string
builtins. Rejected: the census first (it would mostly count
refusals); all of step 16 forward (large, and most of it is not what
the probes are refused for).

**D91. In a string, an index is a whole number or a scalar
variable.** *(User: picked the recommendation, 2026-11-26; step 11a,
Q1, as its review amended it.)* `"$a[0]"`, `"$a[-1]"`, `"$a[$i]"`;
in a slice, two or more of those with commas between, or a range
between two of them. The number is the language's own whole-number
literal: no leading zero, which is octal to perl in silence (T211),
and no more than 2^63 - 1, past which perl's index wraps. To perl an
index in a string is any expression, read as code, and the pieces of
the string are read late (T197), so an index that changed a variable
would show in the pieces before it; with this rule nothing in a
string can change anything, and D57 and D76 have nothing to check
inside one. It is what 178 of the 184 elements in the census's
probes' strings are. Anything else is refused, with a message that
says to take the index into a `my` first. Rejected: an expression
that changes nothing (the lexer reading code inside a string, for
six of the probes' elements); whatever perl takes (calls in an
index, and D57's and D76's walks through a string).

**D92. A `$` or an `@` in double quotes begins a shape of the
language's, or is refused.** *(User: picked the recommendation,
2026-11-26; step 11a, Q2.)* The shapes: `$name`, `${name}`, `@name`,
`@{name}`, `$name[I]`, `@name[I, J]`, `$#name`, `$#{name}`, each
hard against its `$` or `@` (T200). What follows a shape is text, as
perl has it (`"$x's"`, `"$x: "`, `"$x->y"`), except what perl would
take into the variable, which is refused: `::` (T199), `{`, a second
`[`, `->` before `[`, `{`, `@` or `$` (T203), and a character past
ASCII (T205); after a name in braces nothing is. T34's refusal
stands for every other `$` and `@`: `"a @ b"` is text to perl, but
which `@` is text is a table of perl's (`"@-"`, `"@_"` and `"@1"`
are arrays, empty and silent: T204), and "an `@` in double quotes is
an array's or has its backslash" is one line. Rejected: text
wherever perl is silent; refusing `->`, `:` and `'` after a name
too, which would refuse what everyone writes.

**D93. `"$#a"` interpolates.** *(User: picked the recommendation,
2026-11-26; step 11a, Q3.)* And `"$#{a}"`. perl has one reading of
them. `::`, `[` and `{` hard after `$#a` are refused: `"$#a::"` is
`-1` to perl, in silence. Rejected: refusing it.

**D94. The tests written round interpolation's absence stay as they
are.** *(User: picked the recommendation, 2026-11-26; step 11a, Q4.)*
They test what they were written to test, and their models are
records of their steps. New tests use interpolation, and T34's
refusal tests whose shape is now in become tests of what they print.
Rejected: rewriting the models to print through strings.

**D95. An interpolated string is a value, made where it stands; and
what step 11a's review and build settled.** *(User: defaults of the builder's,
from the proposal's "What has nothing to choose", its review and the
build, laid out for him one by one and confirmed, 2026-11-26: "D95 is
confirmed".)* perl compiles a string as one operation of its
own, which the row of dots round it does not take in (T196: `"$x-" .
($x = 5)` is `3-5`). So it is no piece of a row for D57 or D69,
names nothing for D76, freezes no array in a loop's list and names
no scalar for D77 (T209); it is a Str whatever it holds, each piece
made a string as `.` makes one, an array as `join(" ", @a)` does
(`$"` is not in the language); an undef anywhere in it is D48's
fault. **Added to D57**: the right side of `.=` may not be an
assignment of an interpolated string, which perl never makes (T198),
unless the string is one variable, one array, one element, one slice
or one `$#a` and nothing else; however many pieces it has, and
through what D57's refusal looks through (T212). A character past
ASCII hard after a name is refused, perl's rule being Unicode's
tables (T205). From the review's open ends: a blank after an index's
minus is refused; a comma may follow a slice's last index; `...` is
refused. `${\ ...}`, `@{[ ... ]}`, `$$x` and `@$x` wait for step 13,
`"$x{...}"` for step 12. *What the build settled:* a character past
ASCII is refused after a bare name and not after an element or a
slice, where perl has no name to go on with and there are no braces
to write; a slice by one index is refused in a string as outside one,
a comma after it or not (T167); `"$x->$y"`, which is text and a
variable to perl, is refused with the other arrows before a `$`;
and of two faults in one string the left one's is raised, each piece
being joined on before the next is worked out.

**D96. The census imports its probes, with `use v5.42;` in front; a
probe refused by design is kept and not run; and its results are a
JSON file in git.** *(User, 2026-11-26: "it is okay to prepend use
v5.42. tests that we would refuse By Design should be included, but
we don't need to run them. Then if we do bring something back, we
move the tests where they can be run... `make census` should
generate a JSON file of the results. Then WRONG items can be
prioritized, etc. and if we track it in git, it also shows progress
towards the census goals"; and, of pvm's cases, "Lets import them
into t/census/".)* D11 said the probes are copied in and judged;
this says how. All but 21 of the 9,059 programs lacked the line the
language begins with, so without it the census is one refusal;
perl's own answer is taken from the file as imported. The probes
are perl5-son's two sets, Chalk's and pvm's `conformance/mdtest`
programs, 5,786 once copies are one probe. PerlOnJava's unit tests,
which pvm carries, are `Test::More` scripts and wait for step 18;
pvm's parser fragments print nothing and are no probes. Rejected:
reading pvm's cases in place (one corpus shared, and the census
tied to another repository's revision); running the probes as they
are; porting them (D8 bends an example, and a ported probe is no
longer somebody else's).

**D97. The census's verdicts, and its rules.** *(User: accepted as
recommended, 2026-11-26; step 11b, Q1 to Q4: "Sounds good, they
suit me".)* D11's four verdicts, and two more: **WARNS**, the same
output where perl also warns (D15 makes that no agreement, and it
is no WRONG), and **UNJUDGED**, where perl's own output moves with
the hash seed or perl does not end. A REFUSED has a reason, by a
table in the census's script from the compiler's message: `design`
with the decision, `later` with the step, or `open`; the compiler's
messages are not touched. **A probe's reason is its first
refusal's**, and the compiler does not go on past one to find the
rest. **A WRONG may stand in the committed file while it is worked
on, and fails `make test` while it does**, so no step ends with
one: D11's "WRONG is 0" holds at every step's end, and the finding
is in the history. A probe that was SAME in the last commit is SAME
in this one, or is named in `t/census/LEFT-SAME.tsv` with the
decision that moved it. The 206 probes perl itself stops at with
the line in front are kept in `not-perl/`, and never run. Rejected:
a reason on every refusal in the compiler (212 of them); a file
that may not hold a WRONG (the finding is then in nobody's
history); a WRONG marked as known and allowed (the door D11 shut);
one step for the import and another for the rest.

**D98. Hashes are two sub-steps.** *(User: picked the recommendation,
2026-11-26; step 12, Q1.)* 12a is the hash itself: declaring, the
literal and `=>`, elements, `exists`, `delete`, `keys`, `values`,
the count, copying, D76 and the orders, and the runtime's table. 12b
is what stands on it: the freeze in loops and binders, slices,
`%opts`, an element in a string. Rejected: one step.

**D99. In a string, a hash's key is a word or a scalar variable.**
*(User: picked the recommendation, 2026-11-26; step 12, Q2.)*
`"$h{name}"` and `"$h{$k}"`, and nothing else: D91 for a key. To
perl what stands in the braces is code. A slice of a hash in a
string is refused, since its keys would have to be quoted there. It
is what 304 of the 317 keys the census's probes write in strings
are. Rejected: a whole number and a string in single quotes too
(thirteen more keys, and `"$h{01}"` is the key `1` to perl);
whatever perl takes.

**D100. A slice may stand on the left of a list assignment, an
array's and a hash's.** *(User: picked the recommendation,
2026-11-26; step 12, Q3.)* `@a[0, 1] = ...` and `@h{"a", "b"} =
...`, as targets, by D80's order: the right side, every index or
key, then the stores. Step 9 had left the array's out. `%h{...}`,
the slice that gives keys and values, is cut: perl warns of it
where one value is wanted. Rejected: reading only.
*(Building step 12b, 2026-11-26: a slice is the one target of its
assignment, `@h{...} = LIST;`. Beside other targets in brackets,
`($x, @h{...}) = ...`, perl takes it and this refuses it. User: "Leave
the slice as the only target for now.")*

**D101. No `each`, and no loop of two variables, at step 12.**
*(User: picked the recommendation, 2026-11-26; step 12, Q4.)* `each`
was cut already, its iterator being hidden state in the hash.
`foreach my ($k, $v) (%h)` is not taken up: `for my $k (sort keys
%h)` says it, a test has to sort in any case, and a loop of two
variables is a second shape of `foreach` in every pass. It can be
proposed when a program wants it. Rejected: the loop of two
variables now.

**D102. What step 12's review settled.** *(User: defaults of the builder's
on the review's findings, confirmed 2026-11-26: "D102 is confirmed".)* **A word alone in
a hash's braces, and a word before `=>`, is a string only on one
line**: the word and its braces, or the word and its `=>`, with
nothing but blanks between; anything else is refused. perl reads
`true` as the boolean and `v65` as a version string once a line end
stands beside the word (T223, T224), and quotes every other word
across a line before `=>`, which this refuses too, for one rule
with no list. `keys` and `values` are refused before an operator
that binds tighter, as `exists` and `delete` are (T225). An odd
count for a `%` parameter, named or not, is the fault for a wrong
number of arguments, raised as the sub is entered (T226). After a
hash's element in a string, `[`, `{`, and `->` before `[ { @ $` are
refused (T227). `delete` and an assignment to a hash are changes
for D76. A slice on the left stores an undef for each target the
list does not reach; a slice of one there, a hash that is not the
last target, and `@h{...} OP= ...` are refused (T228). `%h` after
`return` is list-shaped (T229). `map { $_ => 1 } @l` stays refused
for its bare comma. And the oracle check's reading rule is mended
before the step's tests are written: it learns where a hash is
counted, copied or handed on, and rejects a `sort` block that does
not only compare `$a` with `$b`, a block that prints between a
`sort` and its `keys`, and a slice of `keys`.

**D104. What building step 12a settled.** *(User: defaults of the
builder's from the build, confirmed 2026-11-26: "D104 is confirmed".)* **Until step 12b, a hash named
in the list of a `for`, a `map`, a `grep` or a `sort`, other than
by `keys`, is refused**: `for my $v (values %h)`, `sort values %h`,
`map { ... } %h`, an element there. The freeze belongs to such a
list (D17, T217), and D98 put the freeze in 12b; taking the list
before its fault exists would be a feature with no fault test.
`for my $k (sort keys %h)` is in, since `keys` are copies and name
nothing (T218). **A blank between a variable and its key's brace,
`$h {a}`, is refused**, as `$a [0]` is: perl takes it. **`exists
$h{k};`, `keys %h;` and `values %h;` alone as statements are
refused**, as any statement that only has a value is, though perl is
silent about them (its `keys` there sets `each`'s place back, and
there is no `each`, D101). **`%h{...}` and `%a[...]`, perl's slices
of keys and values, stay out**, with no step named: the proposal
did not have them and nothing has asked. So do perl's `keys`
and `values` of an array, beside `exists` and `delete` of an
array's element, which the proposal left out: the four are for a
hash alone. **The index or the key of an element that is stored
to may not change a variable that a concatenation on the right
reads**, itself or through a sub it calls: `$a[$i = 2] = $i . "v"`
stores `2v` under perl, which joins the pieces as it stores, after
the index (T230). The compiler had printed `0v` since step 9, and
step 12a's breakages found it; refusing it is D57's answer to the
same habit of perl's. In the runtime **a hash is
the block an array is**, with its keys and values by turns in the
order stored and an index over them, so an array's own block is
three words longer than it was (88 bytes empty, from 64). Rejected:
building the lists without the freeze and adding the fault at 12b
(a program could change a hash under its own loop for one
sub-step, and perl's answer there is a freed value, D102); a
separate block for a hash (a second copy of the collector's
marking and sweeping, the cap's counting and the freeze, for 24
bytes an array).

**D105. A sub or a method with no signature takes any number of
arguments, each worked out, and sees none of them.** *(User: picked
the recommendation for both questions, 2026-11-26: "Q1 (a) and Q2
(a), go with your recommendations". It amends D17's first point and
D72's "a signature always".)* `sub f { ... }`, and when their steps
come `sub { ... }` (14) and `method m { ... }` (17). To perl such a
sub checks no count and has what it was handed in `@_`: `sub f {
return 7 } say f(1, 2, 3);` prints `7`, and `f($n++, $n++)` leaves
`$n` at 2. With `@_`, `$_[N]` and a `shift` or `pop` of no array
refused, as D17 has them, the sub cannot see its arguments, so
nothing it prints can differ from perl's: it is `sub f(@)`, a slurpy
parameter with no name, and is built as one. `()` is still the way to
say "takes none", with its fault. D17's reason for the rule was
`@_`, and the rule had been written wider than its reason: a sub
that ignores what it is handed is the callback everyone writes
(`sub { $count++ }`, which with `()` dies under perl itself), and
259 of the subs and methods in the parts of `stevan/grey-static` he
wants to port have no signature. D80's fault for a slice past the
end among a call's arguments holds whatever the sub is. Rejected:
the same as `()`, any argument a fault (one meaning for two
spellings, and a fault where perl runs on, at that callback);
refusing a call with arguments where the compiler can see one and
allowing it where it can't (two rules); deciding anonymous subs
apart, at step 14.

**D106 to D113. Step 13, references: each question answered with its
recommendation.** *(User, 2026-11-26, before the proposal was
written: "do not ask me questions, I will only agree with your
recommendations anyway." The recommendations are Fable 5.2's; each is
his to overturn. `PLAN.md`, step 13, has the text, the evidence and
what was rejected.)*
**D106.** Four sub-steps: 13a references to arrays and hashes and
elements through them, 13b the whole container through a reference,
13c references to scalars, 13d in a string.
**D107. Reading through undef, or through what is not there, is a
fault, everywhere; storing through it makes the container, as perl
does.** perl makes it on a read too, the variable itself included
(T231 to T233, T48 to T50), and for a whole container dies or makes
by the operator. A fault can be made to agree later and no program
changes. Rejected: perl's behaviour, for elements or exactly.
**D108. A dereference is an arrow, a postfix form (`->@*`, `->%*`,
`->$*`, `->$#*`, `->@[...]`, `->@{...}`) or braces round the whole
container (`@{ }`, `%{ }`, `${ }`, `$#{ }`).** *(The forms with no
braces were taken in by D330.)* Cut: every form with
no braces (`@$r`, `$$r`, `$$r[0]`; T246), a subscript after braces
(`${$r}[0]`), and the key-and-value slices (`%h{...}`, `->%[...]`).
It amends `SURFACE.md`, which had the last two In. Rejected: `@$r`,
`%$r` and `$$r` alone, though 237 of the 795 probes waiting use one:
a third spelling, and it can come in later.
**D109. Every walk over names has one more name, "what references
reach".** A read through a reference names it and what its chain
names; a store through one changes it; a variable whose reference is
taken anywhere is named and changed under it too. D76, D77, D57, D69
and T230's rule all use it (T235 to T238). Rejected for now: a guard
at run time, freezing what an expression read through until it is
done; it is the next move if the census shows the refusals bite.
**D110. `\` takes a named array, a named hash, or a `my` scalar
that is not a loop's variable.** A scalar whose reference is taken
lives in a cell. Cut: a reference to an element (T239), `\(LIST)`,
`\` before a slice, a value, a call or `my`.
**D111. In a string: a chain of subscripts after a variable, each
one D91 or D99 allows, and the whole-container forms.** Cut:
`"@{[ ... ]}"` and `"${\ ... }"`, code in a string.
**D112. A reference is true, defined, and `==` or `!=` to another
reference; any other use of one as a number or a string is a
fault** (D14; T241, T42). `ref` gives `ARRAY`, `HASH`, `SCALAR`,
`REF`, or the empty string.
**D113. Where a value may begin `{` is a hash and `[` an array;
where a statement may begin `{` is a block; what perl guesses at is
refused** (T243, T116, T175): `+{ ... }` or `return { ... }` says
a hash.

**D114. What is done about the review of step 13.** *(Builder's
defaults, Fable 5.2, 2026-11-27, under the same standing
instruction; `PLAN.md`, step 13, "What the review found".)* A store
through a chain changes the head of the chain in every walk, since
making a hop assigns it (T249). A store through a read-only
variable that holds undef is a fault (T250). D77 covers every scalar
a chain in a binder's list reads through, and every container along
the chain is frozen (T251), which withdraws the proposal's "the
block may assign `$r`". Only a variable or an element is made; any
other undef at the head of a stored chain faults (T252). In a
string nothing may be subscripted after a brace form or a postfix
form (T253). `{` is refused first in `say(`, `print(` and a
dereference's braces, and a word alone in any brace form (T254). A
file's variable has one cell from the start (T255). Rejected:
making the hop in the loop variable's copy (WRONG: perl's lands in
the list); freezing only the last container of a chain (perl
prints freed values, T251).

**D120 to D130. Step 16, strings: each question answered with its
recommendation.** *(User, 2026-11-26, of step 13 and standing for
this one, which another session's lead pulled ahead of steps 13 to
15 and handed to Fable 5.2 to build overnight in a worktree: "do not
ask me questions, I will only agree with your recommendations
anyway." The recommendations are Fable 5.2's, 2026-11-27; each is his
to overturn. `PLAN.md`, step 16, has the text, the evidence and what
was rejected.)*
**D120.** Three sub-steps: 16a `q`, `qq`, `qw` and heredocs, 16b
`sprintf` and `printf`, 16c `ucfirst`, `lcfirst`, `rindex`, `chomp`,
`chop`. Left as 16d, not proposed: the case escapes, `substr` with
four arguments, `reverse` of a string where one value is wanted,
`__FILE__` and `__LINE__`, POD, `fc`, `trim`.
**D121. `q`, `qq` and `qw` take one of the four bracket pairs, hard
against the word.** The string ends where perl's ends (brackets of
its kind nest; a backslash takes the next character with it); `q` is
single quotes with the bracket for the quote, `qq` double quotes with
D43 and D91 to D99, `qw` words between blanks. Cut: every other
delimiter, a blank before the bracket, and in `qw` a comma, a `#` or
a backslash (T261). Rejected: perl's whole rule (a `#` that is a
delimiter or a comment by the blank before it).
**D122. `qw(...)` is a bracketed list of strings and nothing else**
(T260): it can be sliced and repeated as `('a', 'b')` can, and is not
the brackets of a `for`, an `if` or a call.
**D123. Heredocs: `<<"END"`, `<<END`, `<<'END'`, each with `~` or
without**, the terminator a word hard against what is before it; one
on a line, and nothing after it on that line going past the end of
the line (T264); `'END'` keeps every character (T262); with `~` a
body line that does not begin with the terminator's blanks, and is not
empty, is refused (T263). Rejected: perl's quoted terminators with
blanks, the empty terminator, `<< "END"`, two on a line.
**D124. A format is a string literal with no variable in it** (T22,
T274), checked as the program compiles. Rejected: a format made as
the program runs.
**D125. The conversions are `%% %s %c %d %u %o %x %X %b %B %e %E %f
%g %G`, with the flags `- + 0 #` and a blank, a width and a
precision as digits or `*`.** Cut: `%i %D %U %O %F` (write the other
spelling), `%a %A`, `%n`, `%p`, `%v`, `%N$`, the size letters, a
flag, width or precision on `%%`, a width on `%c` (T277), a width or
precision of 2^31 or more (T271), an unknown or unfinished one (T270).
**D126. A format wants exactly as many values as its conversions and
stars take: one too few or too many is a fault** (T270; perl warns
`Missing argument` and `Redundant argument`).
**D127. A value is taken as its conversion wants it.** `%s` as `.`
makes a string, padded and cut in characters, `0` padding with zeros
(T268, T269); `%c` as `chr` takes a number; `%d` a whole number cut
toward zero, an Int or a fault (T265); `%u %o %x %X %b %B` the same,
a negative Int as its 64 bits (T266), a Num up to 2^64 as the whole
number it is; `%e %f %g` the double, and a negative-zero Num a fault
(T267, T79). undef is D48's fault.
**D128. `printf` is a statement, as `print` is, to stdout; `sprintf`
is a value, with brackets or without, as `join` is**, and its list is
a list as `join`'s is for D76 and D77.
**D129. `ucfirst` and `lcfirst` are named unary operators, as `uc`
and `lc`, and fault on a first character past ASCII; `rindex` is
`index` from the other end**, in brackets, two or three arguments.
**D130. `chomp` and `chop` are statements on one scalar variable**,
built as the variable assigned itself less its newline or its last
character, made a string as `.` makes one first (T272). Cut: their
values, arrays, hashes, elements, `chomp(my $x = ...)`, `$_`, `$/`.
Rejected: values (a change in the middle of an expression, for D76 to
learn).
**D131. The review of step 16: each finding answered by agreeing,
faulting or refusing, in that order.** *(By the same standing
instruction; the builder's, 2026-11-27, for him to overturn.
`PLAN.md`, step 16, "What the review found".)* A backslash before a
bracket of a `qq`'s own delimiter is refused (T278). `chomp` changes
a Str and leaves any other value as it is; `chop` makes the string
(T279; it amends D130). A bare `%.0f`, no flag and no width, rounds
as perl's own `F0convert` does (T280). `rindex` adds the length of
what it looks for to the position before moving it into the string,
and a sum past 2^63 - 1 is a fault (T281; it amends D129). Under `%e`,
`%f` and `%g` a string whose number is zero and which has a minus sign
is a fault, as a negative-zero Num is (T282). A `*` is a whole number
taken as `%d` takes one, a negative width the `-` flag, a negative
precision none, beyond 2^31 - 1 either way a fault (T283). The format
is checked as its value. The integer conversions are formatted by
hand (C's `%b` is glibc's alone), and so is the model's. A flag or a
precision on `%c`, and `+`, a blank or `#` on `%s`, are refused: perl
ignores them, but for `%.0c`, which it prints as nothing (it amends
D125).

**D24. A string is a sequence of Unicode code points, and the standard
streams are UTF-8.** *(User: picked from three options, 2026-11-24.)* `length`, `substr`, `ord` and `chr`
count code points. The source is ASCII, or UTF-8 with `use utf8`, as
`use v5.42` already demands. perl agrees when it's run with its
standard streams as UTF-8 (`-CSDA`), which is how the oracle ran it
until D39: now the file says so itself, with `use open`.
Strings are immutable in the runtime; since nothing can alias one
(D17), a program can't tell. Bytes, for binary files, are a later
proposal and a separate type. Rejected: perl's two kinds of string
with a hidden flag (the best-known cruft there is); bytes only, Chalk's
choice (`chr` above 255 stops at run time).

**D25. A value is two machine words: a tag and a payload.**
*(User: accepted as proposed, 2026-11-24.)* A 64-bit integer and a double fit in the payload unboxed;
a string, an array, a hash, code or an object is a pointer. Two words
pass in registers under both C compilers' calling conventions.
Rejected: one word with a tag in the low bits, the calculator's D4
(integers would be 63 bits and fault where perl is exact); NaN-boxing
(no room for a 64-bit integer).

**D26. Memory is collected by tracing: a precise, non-moving
mark-and-sweep, with its roots on a shadow stack the generated C
maintains.** *(User: picked from three options, 2026-11-24; step 7.)* With knobs from the start, as the
workbench asks: a collection at every nth allocation, freed memory
poisoned, a heap cap. No reference counts, so no `DESTROY` and no
`weaken`, both refused: a cycle is just collected. Cleanup at the end
of a scope is `defer`'s job, when a step proposes it. Rejected:
reference counting as perl does (it buys `DESTROY` at a known moment
and costs every assignment, and cycles leak); a conservative collector
from a library (no stress knob to find a missed root, and a dependency);
no collector, Chalk's state today.

**D27. A hash keeps its keys in the order they were first stored.**
*(User: accepted as proposed, 2026-11-24.)* perl's order changes with every run, so any order agrees
with perl (D14), and insertion order is the one that makes a run
reproducible without a seed. Rejected: perl's order for a fixed seed
(perl's hash function and its bucket layout would become the
language).

**D28. The runtime has no global state: everything hangs off one
context that every runtime function and every compiled sub takes as
its first argument.** *(User: accepted as proposed, 2026-11-24.)* Concurrency is planned (D5), and the
likely shape is tasks that share nothing, each with a heap of its own
(a64-slight's shape). That is cheap if the heap, the
collector's roots and the fault path were never global, and a rewrite
if they were. Nothing else about concurrency is decided.

## Compiler

**D29. The compiler's passes: lexer, parser, resolver, checker, code
generator; one table of names.** *(User: accepted as proposed, 2026-11-24.)* Each is a file under
`compiler/src/`.

- The **lexer** reads the whole file, with a line and column on every
  token. The parser tells it whether a term or an operator may come
  next, which is what settles `/` as division or the start of a regex.
- The **parser** is recursive descent for statements and precedence
  climbing for expressions, from `perlop`'s table.
- The **resolver** binds every name to its declaration, finds what a
  closure captures, and gives every expression its context (D18).
- The **checker** makes the refusals (D17 to D22) and, later, checks
  types.
- The **code generator** writes C.
- Keywords, builtins and their argument shapes are **one table** that
  all of them read.

An error is a diagnostic with a position, never a node in the tree.
Opal's lessons, each from its code: four stages that each switched on
source text again, so a keyword changed in three places; no positions
anywhere; statements compiled one at a time, so no forward references
and no scopes at compile time; errors as tree nodes that crashed the
next stage.

**D30. A refusal is tested as a golden test of its own kind.**
*(User: accepted as proposed, 2026-11-24; retires the workbench's D7
for this language.)* The
workbench kept compile errors in unit tests because a calculator has
few. Here the refusals are half the language's definition, so a test
of kind `refused` (D10) is a `.pl` that must not compile, with the
compiler's message as its `.expected`. Unit tests stay for what a
golden test can't reach: token positions, the tree.

**D31. The generated C is straight-line: one statement per operation,
each result in a temporary.** *(User: accepted as proposed, 2026-11-24.)* C doesn't order a call's
arguments and clang stops at 256 nested brackets; the workbench met
both (its D25 and D26, and the limit that's still open there) and
called this shape "also right". Starting with it costs nothing here.

## Step 15: `die`, `try`, `catch`

**D140 to D149. Step 15, `die`, `try` and `catch`: each question
answered with its recommendation.** *(User, 2026-11-26, before the
proposal was written: "do not ask me questions, I will only agree
with your recommendations anyway." The recommendations are Fable
5.2's; each is his to overturn. `PLAN.md`, step 15, has the text, the
evidence and what was rejected; `TRAPS.md`, T300 to T315, the
programs.)*
**D140.** Two sub-steps: 15a `die`, `try`, `catch`, `...`, the
unwinding and the line directive; 15b `warn`, `say STDERR` and
`print STDERR`, and the `warns` kind of test. Rejected: one step;
leaving `warn` to a later step.
**D141. Unwinding is `setjmp` and `longjmp`.** A `try` records how
many frames, sorts and freezes are open (the freezes become a stack
in the context) and a `die` puts each back and jumps; `return`,
`last` and `next` leave a `try` by a `goto` that closes it, as they
give back a loop's freezes. It works because the runtime calls no
generated code (D83) and everything a `die` must undo is in the
context; the cost is at a `try` alone. The value thrown is handed
over in the context, and the generated code keeps nothing in a C
local across a `try`. Rejected: a test after every call (a branch at
every call of every program, and a way out through every loop, `map`,
`grep` and sort at each one); C++'s exceptions (D3).
**D142. A `die` throws a value: the message perl makes**, the list
joined as `.` joins, `Died` when it is empty, and ` at FILE line N.`
when it does not end in a newline, N by D34, which is perl's line in
every shape run (T300 to T302). The runtime is handed the list, so
that a reference or an object can be thrown as itself when steps 13
and 17 merge; until then a `die` given one faults. Rejected: making
the message in the generated code.
*(Done for references at the merge of step 15 with 13a, 2026-11-27: one value that is a reference is thrown as itself, as perl's `pp_die` does for a list of one; uncaught it is D112's fault, `a reference where a string is wanted`, where perl writes the address, and so is a reference among several values or in a `warn`. 3800 to 3808.)*
**D143. `try BLOCK catch ($e) BLOCK`, as perl 5.42 has it**: a
statement, the variable always (T53); `return`, `last` and `next` in
it as anywhere (T304); a fault never caught (D13, T306); a sub that
ends in one has no value (D18, T65). Rejected: `try` as a value (perl
refuses it).
**D144. `finally` and `defer` stay Later, refused** (T313): perl 5.42
warns of `finally`, and has no `defer` without `use feature`; both
are for cleanup, and memory is collected. To revisit with files at
step 21. Rejected: `finally` under a second experimental pragma.
**D145. `...` is a statement alone, a `die "Unimplemented"`** (T70,
T315).
**D146. A `die` is never tested and never the left operand of an
operator**, a refusal stricter than perl's warning (T303); and `$x
or die ...;` is refused as D56 refuses every statement joined by a
word operator: `die ... unless $x;`. Rejected: `or die` as a
statement (a second spelling of `unless`; with files, step 21 may
want it, and nothing that compiles now would change).
**D147. A comment perl reads as a line directive is refused** (T74,
T311): a line whose first character is `#`, then blanks, `line`,
blanks and a digit. Rejected: agreeing (a second file name, and
every fault's line moved); refusing only perl's exact shape.
**D148. The text of a `die` and a `warn` is perl's, byte for byte**,
since a program can catch a message and print it; and a `dies` or a
`warns` test compares stderr. A fault's text stays the language's
(D12).
**D149. The `warns` kind of golden test, and stdout and stderr kept
apart**: `t/run.sh` compares stdout, then stderr, as the oracle has
always written a `dies` test; a test that writes to stderr and ends
normally is `warns`; for `warns` and `dies` the oracle check reruns
perl with every warning that is not the program's own `warn` marked,
and fails the test for one. Rejected: stderr in a `same` test (D10's
empty stderr is what shows a warning of perl's); the two streams
mixed (their order is the buffers').

**D150 and D151. What the review of step 15 found: each answered with
its recommendation.** *(User, by the same standing instruction as
D140 to D149; Fable 5.2's defaults, his to overturn.)*
**D150. A `die` or a `warn` whose message is not written to end in a
newline may not stand in a statement, a test, a loop's header or a
default that is over more than one line, nor in the test of a
`while` or an `until`** (T316, T317): perl names there a line its
lexer had reached, or the last statement the loop ran, and the line
is in the message, which a program can print. "Written to end in a
newline": the last of its arguments is a string whose last character
is a newline as written, so that no line is added. A `die` in a
statement of a block, in a sub the statement calls or in a `map`'s
block is in a statement of its own, and only that statement counts.
Rejected: modelling perl's line (a lexer's state, with corners at
`(`, `@a` and a word alone in a hash's braces, and a store at every
statement of a loop's block); refusing every `die` in such a
statement (the newline is what most messages end in). D34 stands for
faults, whose text is the language's own.
**D151. An uncaught `die` after a string read as a number, or a
`**`, underflowed is a fault** (T319): perl's errno is ERANGE from then
on, and perl exits with it, 34 and not 255. The runtime notes the
underflow (the C library's ERANGE, a subnormal, or a zero from digits
that are not all zero) and faults at the `die`, which never exits
with a status perl would not. D12's rejection of following `$!` said
"it would drag in `$!` after every system call"; a read of a number
is enough, and this is the one place it shows today. Rejected:
keeping an errno of the runtime's own (a model of perl's every call
that sets it); faulting at the underflow itself (a fault where
nothing could show it).

## Step 14: closures

**D160 to D165. Step 14, closures: each question answered with its
recommendation.** *(User, 2026-11-26, of step 13 and standing since:
"do not ask me questions, I will only agree with your recommendations
anyway." The recommendations are Fable 5.2's, 2026-11-27; each is his
to overturn. `PLAN.md`, step 14, has the text, the evidence and what
was rejected; `TRAPS.md`, T360 to T369, the programs.)*
**D160. One step, closures and calls through a reference; `state`
and `my sub` are not built.** No probe of the census uses `my sub`
and three use `state`; each has rules of its own (`state` is one
variable per closure value, and a `my sub` cannot call itself by
name, T369). They stay Later, to be proposed when something wants
them. Rejected: all four now.
**D161. A captured scalar lives in a cell, a captured array or hash
is held by its block, and a closure's value is its code and that
row.** A `sub` gives a new value each time it is reached if it uses
any variable declared outside it, the file's too, and inside an
anonymous sub within it; otherwise one value for the whole run, which
is what perl's `==` shows (T363). Rejected: copying values in (WRONG
at once, T360); a fault on `==` between two sub references (perl's
answer is fixed, so it is followed, D14).
**D162. A closure over a `foreach` variable takes a copy, and what
the loop froze stays frozen for good from the moment the closure is
made** (T11, T361): to perl the variable is the element, so the sub
would see a later store; with every store a fault, the copy cannot be
told from it. `$_`, `$a` and `$b` are not seen inside an anonymous
sub (T362). Rejected: refusing it (`my $y = $x;` first still works,
and freezes nothing); perl's alias (an element would have to be a
cell); freezing until the closure is collected (the moment would
depend on the collector).
**D163. A call through a reference is, to every walk, a call of any
sub a reference can be to**: every anonymous sub, and every named sub
that has a `\&name` somewhere. Its changes are the union of theirs,
and it may give a list if any of them may (D18). Rejected: following
the values (no types yet); refusing such a call inside an expression.
**D164. Calling what is not a sub's reference is a fault**, by
D107's two messages: `undef where a reference is wanted`, and `not a
reference to a sub` (T366).
**D165. Refused: `&$f(...)`, `&{$f}(...)` and `->&*` (D21); `sort $f
LIST` (step 10's rule); `last` and `next` to a loop outside the
anonymous sub** (perl leaves the caller's loop and warns, T365); a
prototype or an attribute; `wantarray` and `@_` (D17, D18); a named
sub in a block (T31).

**D166. What is done about the review of step 14.** *(Builder's
defaults, Fable 5.2, 2026-11-27, under the same standing
instruction; `PLAN.md`, step 14, "What the review found"; T370 to
T376.)* A call through a reference works out its arguments, then the
whole of what stands before the arrow, then checks it is a sub's
reference, then calls; in every walk what stands before the arrow is
the last part of its call, and the value called is kept in a slot for
the whole call (T370). The capture of a loop's variable is refused
when the loop's list names any scalar variable anywhere, or reads
through a reference to a scalar (T371). A captured loop variable is
still read-only, in every sub written in the loop (T372). `\&name` is
refused before `->`, `(`, `[` or `{` (T373). The arrow may be left
out only after a subscript, or after the brackets of a call through a
reference (T374). `__SUB__` is refused outside an anonymous sub, and
in a `map`, `grep` or `sort` block inside one it is that sub. "Uses a
variable from outside" counts the uses inside nested anonymous subs
(T375). A parameter is a cell before its defaults run when a
default's closure uses it. `my $f = sub { $f->() };` is refused with
a message that says `my $f; $f = sub { ... };` or `__SUB__` (T376).
The fault for a list where one value is wanted names an anonymous
sub as `an anonymous sub`. Rejected: working out the sub before its
arguments (WRONG, T370).

## Step 17: classes, roles and the object system

*D180 to D186 were numbered D160 to D166 when written, in commits of
2026-11-27. Step 14 took D160 to D166 first and holds D167 to D169,
so at the merge they moved past D170 to D179, which keep their
numbers; they stand first here, in the order they were made.*

**D180. An object may be one of several representations, a scalar, an
array, a hash and so on, with a protocol for its construction that a
class can hook into at each part: `stevan/p5-UNIVERSAL-Object`'s,
adapted, not copied.** *(User, 2026-11-27: "a feature I want to
support in Curly. Again, it is a perl specific implementation, which
I do not want to copy, but I do want to adapt the functionality in
provides." Of `stevan/p5-MOP` the same day: "very Perl specific, but
most of the API is usable for Curly (with some adaptations and naming
adjustments).")* perl 5.42's `class` has neither: an object is of
the reftype `OBJECT`, and nothing between `new` and `ADJUST` makes
the instance (`PLAN.md`, step 17; claims `17-reftype` to `17-new`).
So it is an exception to D2 (D5) with no referee yet; the sub-step
that builds it proposes one. Rejected: the module's mechanism
(`bless`, `%HAS`, a hash with locked keys), which D19 cut.

**D181. Roles are refereed by a perl with Stevan's roles: the branch
`slittle/roles-v3-pr` of `stevan/perl5`, which implements the roles
algebra, made a patch that `patchperl` applies to perl 5.42.0, so
that it is rebuilt as the oracle is.** *(User, 2026-11-27: "it should
be sufficient to mock this up. A patch could be extracted and
patchperl used, to make it easy to rebuild.")* It answers what D5
left to the step: roles still have no perl 5.42 to agree with, and
this perl stands in for one, asked only of a program with a role in
it; every other program is perl 5.42's alone (D10). Found the same
day: the branch is blead's (5.43.10), and its commits do not apply to
5.42.0 as they are, sixteen hunks of source to port by hand and the
generated files to make again; whether to port it or build the branch
as it is was open, and D186 ported it. Rejected, by being overtaken: the
algebra's own tests as the model, which step 17's note had asked;
with a perl that has roles, programs are run.

**D182. The runtime holds the core of the object system,
bootstrapped: `class Object`, `role Role` and `class Class`, where
`Class` does `Role`, `Role` and `Class` are subclasses of `Object`,
and `Object` is an instance of `Class`. Every class and role a
program declares is an instance of `Class` or of `Role`, created
internally.** *(User, 2026-11-27: "This should be sufficient to call
classes & roles done from a users perspective.")* It is the structure
of `stevan/p5-MOP`, where `MOP::Class` does `MOP::Role` and both are
`UNIVERSAL::Object`s, with the piece that module leaves implicit,
taking a package's stash to be its class's instance, made explicit.
It brings forward that much of step 28 and no more: "we do not need
to build the full MOP functionality to make classes and roles work."
Rejected: the whole metaobject protocol at step 17, which roles and
classes do not need.

**D183. The metaobject protocol is an API that shows a program the
instances D182 makes; `stevan/p5-MOP`'s API is its starting point,
adapted to what makes sense where.** *(User, 2026-11-27, as "my
thoughts about it for now": "It's also possible the MOP could go in
an entirely different direction as well.")* A class may be looked at
while the program runs, and not changed while it runs. Wrapping or
replacing a method is never done while the program runs: if at all,
it is a feature of compiling. Making a new class while the program
runs is wanted only if it costs a declared class nothing, and is
doubtful even then: not decided. The protocol stays step 28's.
Rejected: changing a class while the program runs; wrapping or
replacing a method while it runs ("always a bad idea").

**D184. `DEMOLISH` is left out for now**, to be taken up when
something needs it. *(User, 2026-11-27.)* D19 cut `DESTROY`, and the
collector (D26) frees an object at no moment a program can see, so
nothing in step 17 asks for it. Rejected: taking it with the rest of
`p5-UNIVERSAL-Object`'s protocol.

**D185. Step 17 is split into sub-steps**, the cut made by its
proposal. *(User, 2026-11-27: "We can still split up 17, I think that
makes sense.")* A first cut is in `PLAN.md`, step 17: classes as perl
5.42 has them on the bootstrapped core, roles, and representations.
Rejected: one step, whose size, "large", was written before roles,
the core and representations were in it.

**D186. The roles perl is Stevan's branch ported to perl 5.42.0**:
a patch in the repository, `tools/perl-roles/roles-5.42.0.patch`,
applied to 5.42.0's source by `patch -p1` or by `patchperl` through a
plugin beside it. *(User, 2026-11-27: "port it", picking the
recommendation of D181's open question.)* Every construct of a role
program that is not a role is then refereed by 5.42.0's code, but for
what blead's class layer brings with the roles (`PLAN.md`, step 17,
"The port, as built"). **Plain perl 5.42.0 stays the oracle for every
program with no role in it** (D10): the roles perl carries blead's
rework of classes, and is not 5.42 for a class (`17-method-count`).
Rejected: building the branch as it is, which is blead's (5.43.10) and
would referee everything else in a role program by a perl that is not
5.42.

**D170 to D177. Step 17's proposal: each question answered with its
recommendation.** *(User, 2026-11-27: "take all the recommendations",
of Q1 to Q8 in `PLAN.md`, step 17, "The proposal", which has the
text, the evidence, T400 to T421, and what was rejected.)*
**D170. Three sub-steps, and the core from the first** (Q1): 17a
classes as perl 5.42 has them, on the core of D182 built from the
start, its three names held back from programs; 17b roles, by the
roles perl; 17c representations and the construction protocol.
Rejected: plain records for classes at 17a and the core at 17b.
**D171. A class's block holds declarations only** (Q2, T408, T411):
`field`, `method`, `my method`, `ADJUST`. No `my`, no statement, no
`sub`, no `use`. Rejected: `my` in the block with perl's meaning
(undef until the block's place in the file is reached); `sub` in a
class, which perl calls as a method with the class's name or an
object first.
**D172. A method call reaches every method of its name** (Q3, T406):
the program is one file until step 18, so every class is known as it
compiles. A call is list-shaped if any method of its name is, and
D18's fault is raised at run time by the method reached; every walk
over names (D18, D57, D69, D76, D77, D109, T230's rule) takes all of
them; a name no class has is refused. Rejected: refusing a call whose
methods disagree in shape; types to narrow the set (step 25).
**D173. `new` on a class's name alone, and `__CLASS__->new` in a
method** (Q4, T411). Rejected: `$obj->new` as perl has it, a class
named by what a value holds.
**D174. The surface of 17a** (Q5): `:writer` in; `class NAME;` with
no block, `class NAME VERSION` and `:isa(NAME VERSION)` out until a
step wants them.
**D175. `$self` is read-only, and a field is a container** (Q6, T412,
T413): a loop over it freezes it (D17), `\` reaches it (D110), and
D109 knows it. Rejected: `$self` as perl's assignable variable.
**D176. An object is a reference by D112** (Q7, T414): true, `==` and
`!=` by identity, `ref` and `blessed` its class's name, `reftype`
`OBJECT`, a fault wherever a number or a string is wanted. Rejected:
a string for an object (perl's is its address).
**D177. `Object`, `Role` and `Class` are held back** (Q8, T415):
refused as a class's name and after `isa` until the metaobject
protocol (step 28) shows them. Rejected: letting a program see them,
where `$o isa Object` would be true here and false under perl.

**D178. What is done about the review of step 17.** *(Default: the
builder's, 2026-11-27, on the review's seventeen findings, T422 to
T437; confirmed by Stevan the same day: "I accept the builders'
defaults". `PLAN.md`, step 17, "What the review found", has each.)* **A class is a package**: a bare call of the
program's sub in a class is refused, and `main::NAME(ARGS)` taken in,
which is what perl needs there (T422); no method, reader, writer or
`my method` of a name `use v5.42` imports, of a special block's, of a
class's, or `N` of `C` beside a class `C::N` (T423, T425); every part
of a class's name begins with a capital letter and is none of the
packages perl holds by the end of the preamble (T426). **`my method`
and `->&`**: not of a perl word, `->&` after its `my method` and of
nothing else, on `$self` alone, no `my method` beside a method of its
name (T424). **The orders**: `new` is handed places, its keys read at
the call and each value copied at its field's turn (T427); the walks
see `new` as every default and `ADJUST` of the class and its parents,
and of every class below for `__CLASS__->new`, a reader as a read and
a writer as a store (T428); the invocant is the first argument in
every shape (T429). **Names in a class**: a field is seen from its
declaration on; `$self` is no parameter, `my` or field, and no `my`
or parameter takes a field's name (T430); `SUPER::` is the parent of
the class written in, resolved as the program compiles, on `$self`
alone, never `SUPER::new` (T431); a scalar field is a cell from
construction, `\$self` refused, `ref \$o` is `REF` (T432); in a role,
no `SUPER::` and T422's rule (T433). **The rest**: attributes
written hard against their brackets, once each (T434); the
constructor's faults before any of it runs (T435); a field's
declaration a statement to D150 (T436); the core gives a program's
classes no method to dispatch to (finding 16). Rejected: keeping
"a method is a sub to every rule of step 8" as the whole account of a
call in a class, which the review showed is WRONG eight ways.

**D179. What of perl's `class` we do not want.** *(User, 2026-11-27:
"The class system as it is in perl is kind of broken. So I'd like to
be stricter than it and not repeat bad or poorly designed features",
and of the list below, worked out from T400 to T437: "record that
too".)* Each is something perl 5.42 does that Curly will not repeat:
it refuses or faults instead, which D2 always allows. Where the
answers so far already do, the entry says so. **The two items that
were left open are answered by D187** (Stevan, the same day): a
parameter given twice is a fault, and the construction order stays
perl's for 17a.
- **A lax constructor.** An odd count of arguments only warned (T402):
  a fault, already. A parameter given twice, the last silently winning
  (T403): **not wanted: a fault, by D187**. Unknown
  parameters reported only after every `ADJUST`, in hash order
  (T404, T435): a fault before anything runs, already (D178). `new`
  on an object as well as a class (T411): refused, already (D173).
- **A construction order that surprises.** Every field of every class
  before any `ADJUST` (T400), and each argument copied only at its
  field's turn, after the defaults above it have run (T427): **kept
  as perl has it for 17a, by D187**, and taken up again at 17c with
  the construction protocol (D180). Being stricter here would mean
  refusing whatever would let a program see the order.
- **The package showing through.** A bare `helper()` in a method being
  `P::helper` (T422), a method named `floor` or `END` silently being
  none (T423), a method of a class's name hiding the class (T425), a
  class named `v65` or `UNIVERSAL` (T426): refused, already (D178).
- **Two kinds of callable.** A `sub` in a class, callable as a method
  with the class's name or an object first (T411): refused, already
  (D171).
- **Mistakes that are only warnings, or allowed.** A method redefined
  (T409), `$self` assigned or declared again (T413, T430), a field
  hidden by a `my` or a parameter (T430), `method m;` in a class
  (T419): refused, already (D175, D178).
- **A class's block that is ordinary code** (T408), running where it
  stands so that a `my` in it is undef until then: declarations only,
  already (D171).
- **`UNIVERSAL`'s methods on every object** (T416), and a class's own
  `isa` or `can` over them: refused, already.
Rejected: perl's `class` as the whole of the design, with Curly
refusing only where it must.

**D187. A `:param` given twice to `new` is a fault; the construction
order stays perl's two passes for 17a.** *(User, 2026-11-27, answering
D179's two open items.)* (a) `P->new(x => 1, x => 2)` is a fault that
names the parameter, found with the odd count, the unknown name
and the missing one, before any of the construction runs (T403, T435;
D178 already put the other three there). (b) Construction is perl's
two passes, every field of every class from the root down and then
every `ADJUST` from the root down, each argument copied at its field's
turn (T400, T427, as D178 answers it); it is taken up again at 17c,
with the construction protocol (D180). Rejected: the last one given
winning, as perl has it, in silence (D179: a lax constructor); for
now, a walk that refuses whatever would let a program see the order
of construction, which would refuse most `ADJUST`s that print and
every default that reads a variable a default above it changes, and
is better decided beside the protocol that may change the order.

**D332. Roles (17b): composition flattens a role into each class that
does it, a role's code compiled once for each such class, in the roles
perl's order of construction.** *(User, 2026-12-01: "Yes, the
construction order is fine. Go with your recommendations for 2, 3 and
4", on the builder's questions after probing the roles perl, T799 to
T812.)* (a) **The order is the roles perl's** (T799), within perl's two
passes (D187): first every class's fields, root first, a class's roles'
fields before its own and a role's sub-roles' before the role's, in the
order `:does` names them; then every class's `ADJUST`s, root first, a
class's own before its roles' and a role's before its sub-roles'. A role
reached by two paths is composed once (the algebra's identity: a method
or field is the same when it comes from the same role). **That sentence
was wrong about the roles perl, and holds again since D336's mending**
(the review of 17b, T813, T814): it composed such a role once a path,
its fields doubled and its defaults and `ADJUST`s run twice, and through
a diamond the method that won moved with the order of `:does`. The claim
rested on `17b-diamond`, a probe with methods alone, which could show
neither. Stevan chose to mend the branch (D336), and the mended perl
composes it once, where the first path reaches it. (b) **A role's
code is compiled once for each class that does it**: its methods,
readers, writers, `my method`s, fields' defaults and `ADJUST`s are
functions of that class, its fields at fixed places in that class's
instance, after the parent's and before the class's own. So dispatch,
the code generator and every walk stay as they are: a role's method is
a method of each class that does it (D172), and `__CLASS__->new` in a
role is the call of every class at or below one that does it (D178,
T428). **What composition gives**, as the roles perl does: a class's
own method over a role's, a role's over an inherited one (T808); a role's
fields private to it, conflicting with a field of the same sigil and name
in the class or another of its roles and never with a parent's (T811,
`17b-field-private`); a required method (`method NAME;`) satisfied by
the class's own method or reader, another of its roles', a parent's,
or the role's own sub-role's, and not by a `my method` (T808, T809).
Rejected: one copy of each role's code, finding its fields' places
through the object's class as it runs (less C, but a lookup on every
field a role touches, and the walks would ask which class's places
apply); the two passes in one order through the roles, which the
obvious build does (WRONG, T799).

**D333. What 17b refuses or faults.** *(User, 2026-12-01, the same
answer as D332: the builder's recommendations, each against a program
run under the roles perl.)* Where the roles perl dies at construction,
prints what a composition got wrong, or allows what is only a mistake,
the language refuses at compile time, or faults:
- **Bugs of the branch's, refused**: a `:param` field a class reaches
  through two paths of roles (T800: perl dies `Required parameter 'x'
  is missing for "B" constructor`; **withdrawn by D336**, whose mending
  composes the role once, so that the program prints `7` and 17b agrees);
  a parameter's name twice anywhere in
  what a class is made of, its parents, their roles, its own fields and
  its roles' (T801: perl dies at construction, where two classes of one
  chain are a compile error to it).
- **Allowed by perl, refused**: a class doing a role a parent already
  does, which makes two copies of the role's fields and runs each
  default and `ADJUST` twice (T802); `:does(R, R)`, and a method twice
  in a role (T803).
- **Composition's own errors, refusals**, all of a class's reported at
  once as perl reports them (`17b-composition-errors`): a required
  method not provided, a method in two roles that the class's own method
  does not resolve (an inherited method or a reader of the class's does
  not, T804, T808), a field in two of them, a class's reader beside a
  role's method (T804).
- **`EXPR does ROLE`**: ROLE a role of the program, by its name and
  nothing else (`does $n` refused, T806); `does` of a class's name, of
  a name that is no class or role, and `isa` of a role's name, refused,
  being false whatever the object (T807); an object answers, undef is
  false, and anything else is a fault (T805: perl takes a string as a
  class's name, `"C" does R` true where `"C" isa C` is false). Its
  operands bare beside `==`, `&&`, `? :` and what is looser, as `isa`'s
  are (T810). `does` is no method's name, no sub's, and `->does` is
  refused as `->DOES` is (T806, T416).
- **The surface**: `role NAME { ... }` at the top level, its block
  holding what a class's does (D171) less `sub` (a role's `sub` is not
  composed, T421; D323's class methods are a class's alone) plus
  `method NAME;`, a required method, with no signature or attribute
  (T809; still refused in a class, T419); a role's name a class's by
  D178 and D177, shared with the classes (`17b-names`); `:does(A, B)`,
  once, with a comma and a blank between names and nothing else (T812,
  T434), on a class or a role, each role declared above it (D20,
  `17b-role-later`); no `:isa` on a role. Refused besides: `role NAME;`
  and `role NAME VERSION` (as D174 has them for a class); `SUPER::` in
  a role and a bare call of the program's sub there (T433, D178);
  `R->m` and `R->new` of a role (`17b-role-call`, `17b-role-new`).
Rejected: agreeing with the branch where it dies or runs twice (a
program that relies on either is a bug of its own); taking `does` of a
string as perl does (D173's reason: a class named by what a value
holds).

**D334. A program with a role in it is refereed by the roles perl, as
a second oracle.** *(User, 2026-12-01, the same answer.)* A golden test
whose source declares a `role` has its `.expected` written by
`$CURLY_PERL_ROLES` (default `/opt/perl-5.42-roles/bin/perl`, made by
`tools/perl-roles/build.sh`) in `make oracle`, and is held to it by the
oracle check; every other test stays with `$CURLY_PERL`. `make doctor`
fails without the roles perl, as it does without 5.42: the checks do
not skip. `claims.py`'s `roles` rows already run under it. The
environment's setup script builds it after 5.42 (about three minutes
on four cores) and names it, so a session starts with both. Rejected:
building the branch as it is (D186's reason: a role program's every
other construct refereed by a perl that is not 5.42); skipping the
role tests where the roles perl is missing (a check that skips is
trusted when it proved nothing).

**D335. What is done about the review of step 17b.** *(The builder's
defaults, 2026-12-01, on the review's findings 3 to 16, T815 to T826;
confirmed by Stevan the same day, all but one: "Go for the simpler
version with #2, and your recommendations for 1, 3 and 4", #2 being
the fields' conflicts, below. Findings 1 and 2, T813 and T814, the
diamond, are D336's.)* **A role stands where it
is written** (T815, T816): every role is read once in its own right,
whether or not a class does it, its names resolved against the file as
it stands at the role and in the role's own order, with the checks perl
makes at a role's declaration (a field conflict among its sub-roles, or
between it and one of them, T821); the copies into each class are deep,
every node new, and change only the places of fields (T819, a `same`
test). **Names** (T817): no sub, method, reader, writer, `my method` or
class method is named as a role, nor `N` in `C` beside a role `C::N`,
as T407 and T425 have it for a class. **Composition**: a role is
composed over its sub-roles, its own method or reader winning and its
own method resolving their conflicts (T820); a class's reader or writer
beside a role's method, reader or writer of its name is refused, and a
class's method wins over any of them (T818); **a field's name, with its
sigil, is once in a class and every role it is made of**, its roles'
roles too, and once in a role and every role below it: refused
otherwise, the simpler rule Stevan chose, where perl checks a class
against its direct roles alone (T821: the class's `$x` beside its
role's sub-role's `$x` runs, `12`, and is refused here); a parent's
fields stay apart, as at 17a (T811); a requirement is met by a
method, a reader or a writer (T823, agreed for a writer) and never by a
class method (refused, perl takes it); a role reads its own fields
alone, a sub-role's too being refused (T824: perl reads undef); a role
a parent does is found by every role each side does, sub-roles too
(T825); `method m;` beside `method m { ... }` in one role is a method
twice (T826). **The guard of D178, T430** takes the fields of the
code's own origin, the class's or one role's (T822). **The tests**: the
origin rule's two silent cases as `same` tests (finding 13), `does` of
`ref $o`, `defined $o` and an array as faults written by hand (T826).

**D336. A role reached by two paths: the branch is mended first, so
that the roles perl composes it once, and 17b agrees with it.** *(User,
2026-12-01, choosing "Fix the branch first" of the three options in
`PLAN.md`, step 17, "What the review of 17b found": refuse every such
role, refuse those that can show the doubling, or mend the branch.)*
Answers T813 and T814, which reopened D332(a). The roles perl composes
a role once a path today, doubling its fields and running its defaults
and `ADJUST`s twice; the algebra says a role reached twice is the same
role, once. So the referee is changed, in `class.c`, and
`tools/perl-roles/roles-5.42.0.patch` made again, before 17b is built
on it; where in the order of construction the one copy stands, and
whether a method one path overrides and the other does not is then a
conflict (the algebra's rule: the same only when from the same role),
are the mending's to propose. **Where and how** (Stevan, the same day:
"Put the fix in curly for now, the branch in stevan/perl5 is old and
not being used", and "Your reading of 'composed once' is fine"): the
mending is made in `tools/perl-roles/` alone; the one copy stands where
the first path reaches it, in both passes (the diamond of T813 gives
`B.f L.f R.f C.f`, then `C L B R`); and two methods of one name are the
same only when they come from the same role, so where one path
overrides the shared role's method and the other does not, that is a
conflict, whatever the order of `:does` (T814). **As made** (the same
day; `tools/perl-roles/README.md`, layer 5): a role keeps its own parts
alone, and a consumer walks every role it is made of once by identity;
slots are judged by the role they come from, over every role a class is
made of, so a class's field beside its role's sub-role's is a conflict
there as D335 has it here; and a role of unit syntax is sealed when a
class composes it before its scope ends. perl's whole suite, the
branch's `t/role/` and a new `role_diamond.t`, Curly's 3,270 golden
tests as the oracle, and `claims.py` hold under it. Rejected: refusing every such role (one
rule, never WRONG, but it loses the diamond roles are for); refusing
those that can show the doubling (three parts, built around a bug).

**D337. What is done about the review of step 17b's build.** *(The
builder's defaults, 2026-12-01, each a refusal, which D2 always allows;
confirmed by Stevan the same day: "D337 is confirmed, and for T827 I want
the refusal". Of a role's code reaching no class method, (c): "this is
fine, it should not know about the classes that do it".)* (a) **A role's `my method` may not name a field**, of
its role or any (T827): the roles perl finds the field at its place in the
role, which in a class that does the role after another role, below a
parent with fields, or over a sub-role with fields is another field, and
reads or changes that one; a sub with no name in such a `my method` too.
Rejected (Stevan): mending the roles perl a second time, as D336 did,
which would let a role's `my method` read its fields. (b)
**A field may not be named as a file variable that a default above it, of
its origin, names** (T828, 17a's as much as 17b's): perl goes on reading
the file's variable in every default below, where the language read the
field. (c) Four refusals the review found with untrue messages say what
perl does now: `__CLASS__->m` of a class method in a role (the role is read
where it stands, and reaches no class method), a class method beside a
role's method of its name (the roles perl takes the role's method in
silence), a reader or a writer beside a method of its name in one role
(perl warns and takes the first), and a `my` beside a role's field. The first is the design and
not a gap: a role knows nothing of the classes that do it, so its code
calls no class method of theirs (Stevan).

**D338. Representations (17c) are refereed by a translation: each class
with a representation written as the package of blessed references it
means, which perl 5.42 runs (`tools/repr-referee/`).** *(User,
2026-12-01, taking the recommendation: "I agree with your
recommendations for 1-8".)* It answers what D180 left to the step. perl
5.42 refuses `:repr` (`Unrecognized class attribute repr`, and the roles
perl too: T832), and erasing it leaves `$$self` to die, so it is an
exception to D2 (D5). But Perl has had representations since 5.000, as
a reference blessed into a package, and only `class` has no way to
spell them: so `translate.pl` writes `class NAME :repr(R) { ... }` as
`package NAME { ... }`, its `new` blessing a copy of its arguments (or
a sub that calls the one given, D340) and running every `ADJUST` from
the root down, each `method` a sub whose first argument is checked as
perl's `method` checks it, installed once the program is compiled
(T831); and every other line of the program as it is. **What a class
with a representation means is that translation**, run by perl: perl
does the dereferences, the `push`, the `keys` and the calls. It shares
no code with the compiler (D7), refuses (exit 2) what it cannot
translate exactly, and is held by its own tests: programs beside the
blessed packages written by hand, which must print what those print
(`check.sh`; three breakages of it go red). A test with `:repr` in it
is refereed by it, as one with a role is by the roles perl (D334), and
by the roles perl under it when it has both. Rejected: a patch to the
roles perl's `class.c`, so that perl itself has `:repr` (the strongest
referee, and weeks in perl's internals); a model in Python (a reading
of Perl, where the translation leaves perl to do the work); erasing the
attribute (perl's object is no array).

**D339. What a representation is, and where it may be (17c).** *(User,
2026-12-01, the same answer.)* (a) **Four, named as `reftype` names
them**: `:repr(SCALAR)`, `:repr(ARRAY)`, `:repr(HASH)` and
`:repr(CODE)`, so `reftype $o` prints what perl prints of the
translation (`REF`, of a `SCALAR` one while it holds a reference, as of
any scalar's reference: T835, T242). No `INT`, `NUM` or `STR`: perl cannot tell them apart, a
blessed scalar being `SCALAR` whatever it holds, and to tell them apart
is a type's work (step 26). (b) **On a root class only**: a subclass
has its parent's representation, and naming one beside `:isa` is
refused; a class with a representation and one without (perl's
`OBJECT`) never `:isa` each other, either way. (c) **No `field`, and no
`:does`, in a class with a representation**, or in its subclasses:
there is no place for a field in a blessed array without inside-out
machinery, and the roles perl composes roles into its own `class`
alone, which the translation is not. Its block is otherwise a class's
(D171): `method`, `my method`, `ADJUST`, and `sub` for class methods
(D323). (d) **The class is the referent's, not the reference's** (T829):
`\@$self` is the instance itself, `ref` gives the class and `==` says
the same, while a copy, `[@$self]`, is a plain array. (e) An instance
printed, or made a key, is D112's fault, as every reference is (perl
writes `E=SCALAR(0x...)`, T835). Rejected: `INT`, `NUM` and `STR` as
three (a check on every write, which is step 26's); a field in a
representation's class; roles in one, for now.

**D340. How an instance with a representation is made (17c).** *(User,
2026-12-01, the same answer.)* (a) **`new` copies what it is given**,
by the representation: `SCALAR` exactly one value (`\(my $v = $x)`);
`ARRAY` any list (`[@_]`); `HASH` pairs (`{@_}`), where an odd count or
a key given twice is a fault, as D187 has it for a `:param` given twice
(perl lets the last win in silence, T833); `CODE` exactly one code
reference, or an instance whose representation is `CODE`. Any other
count, or a `CODE` given what is not code, is a fault. So writing to an
instance writes to nothing of the caller's. (b) **`CODE` wraps the code
given in a new sub that calls it** (`sub { goto &$f }`), so that every
representation is a fresh value: blessing the code itself, as `bless
$f` does, makes the caller's `$f` the object (`ref $f` is the class),
and a second `new` with it moves the first object to another class
(T830). (c) **Then every `ADJUST`, from the root class down**, each
seeing `$self` made; `new` is called on a class's name alone (D173).
(d) **The construction protocol's hooks** that D180 named, a
`BUILDARGS`, `CREATE` and `REPR` a class could replace, **are left out
until a program needs one**, as `DEMOLISH` is (D184): the fixed `new`
above and `ADJUST` are the protocol. So D187(b)'s order for a class
with fields stays perl's two passes, and is not open any more. (e)
**`sub :isa(Supplier) () { ... }`**, sugar for `Supplier->new(sub ...)`,
is cut: perl refuses it (`Invalid CODE attribute`, T834), and `:isa`
already says "a subclass of". Rejected: blessing the code given in
place (T830); a key given twice winning, as perl's hash assignment has
it; the hooks now.

**D341. What is done about the review of step 17c's proposal.** *(The
builder's defaults, 2026-12-01, each agreeing with perl or refusing,
which D2 always allows; confirmed by Stevan the same day: "I confirm".
(c) built at once, before the rest of 17c, as it mends a WRONG of 17a:
`t/4770` to `t/4775`, from `briefs/step17c-refusals.py`.)* (a) **The referee's mistakes
are mended in it** (T836, findings 4 to 9): its check of an instance
gives back nothing, so an empty method gives the empty list; a header
or a signature over lines, `__CLASS__` in a default, a method named
`field`, `$self->{y}`, `->$#*`, a variable named `$map` before `/` and
a pattern after `say` are translated; `__CLASS__` in a sub within a
method and `new` on an instance are refused or die, as perl's `class`
and D173 have them; and each is a test of `check.sh`. (b) **A `CODE`
instance holds the code it was given, and a call through it calls that
code, with that code as the reference it was called through** (T837),
so `__SUB__` is the code given, as under `goto &$f`; an instance made
of an instance holds the innermost code. This replaces the proposal's
copy of the function and its captures, which would print `Supplier
not f`. (c) **A class may not be named as a reftype perl gives**
(T838): `SCALAR`, `REF`, `ARRAY`, `HASH`, `CODE`, `GLOB`, `LVALUE`,
`FORMAT`, `IO`, `VSTRING`, `REGEXP`, `INVLIST`, `OBJECT` and `UNKNOWN`
(perl 5.42's `sv_reftype`), and `Regexp`, the class of `qr//`. perl's
`isa` is true of such a name for any instance whose referent has that
reftype, whatever its class, so `$o isa OBJECT` of any 17a object is
true, where 17a prints false today: a WRONG of 17a as built, which this
mends by refusal, as D177 refuses `Object`, `Role` and `Class`. The
refusal of `isa` of a name no class has stops saying that perl gives
false for it. (d) **A `HASH` representation's `new` gives its keys
every hash's faults** (T839): an undef key, and a reference as a key
(D112), besides D340's odd count and key twice. Rejected: agreeing with
`isa`'s reftype rule (a reftype's test in every `isa`, for names no
class should have); the referee's words for a count and a non-instance
made perl's (finding 9: faults all, so no `.expected` holds them; the
README says so).

**D342. What is done about the review of step 17c's build.** *(The
builder's defaults, 2026-12-01; none changes what a program means. Of
the one question left to him, Stevan, the same day: "No, those should
not be allowed.")* The review found no WRONG. (a) **The referee** reads a
`/` after a subscript's `}` as division (`$self->{n} / 2`, finding 1, `t/brace-division.pl`); loads no module
a plain run does not (finding 6: `Sub::Util` brought `List::Util`,
`Exporter` and `XSLoader`); checks an instance with `UNIVERSAL::isa`, so
that a class's own `isa` is not called (8); and `check.sh` fails a
`refuse-` or `dies-` test whose words are missing (7). (b) **Messages
made true** (2 to 4, T840, T841): `\` before a whole dereference says
perl gives the reference itself, and before a slice that it gives a
reference to each element, where 13b said the second of both; `isa` of a
name no class has no longer says perl gives false (it is true of
UNIVERSAL, and of `main::NAME`, for which the message says so), and
`isa Regexp` names the class of `qr//`; `:repr()` says to name the
representation. (c) **The oracle** finds `class Row:repr(ARRAY)`, with
no blank before the colon (5). (d) **A fault message shows no half
character** (9): `rt_new_args` and `rt_repr_new` cut a name or a key
at a character's start, `t/4734`. (e) **`\@$self`, `\%$self` and
`\$r->@*` stay refused** (T840, Stevan): perl gives the reference itself,
which the program has already, and D110's row stays Cut. Rejected: taking
them in, which the class on the block (D339) would have made right.

**D343. Perl and Curly meet in one direction: Perl uses Curly modules
(step 18c); Curly calls Perl only as an actor on a thread of its own, if
step 29 wants it; and `bless` stays out of the language.** *(Stevan,
2026-12-02: "Curly calling Perl should be discouraged, but not
impossible... Curly's (not yet designed) concurrency features might be
the only compelling reason"; "I agree this feels better than the bless
proposal".)* Moose's way: a codebase moves a class at a time, with only
as much interoperation as that needs. A Curly module is perl 5.42's once
erased (D2), so it ships as source perl runs and as a compiled library,
one test suite over both, and a moved class is held by the program's own
tests. Old styles of Perl, classic OO and Moose or Moo, reach Curly
through a translator (PPI) that rewrites to the equal or refuses, never
by taking `bless` back: D19's one object system holds. Curly calling Perl
is a perl interpreter owned by one thread, spoken to over a channel,
values copied. Rejected: `bless` of a reference made on the spot, into a
package (proposed 2026-12-01, `PLAN-ARCHIVE.md`, "Withdrawn: packages as
classes"); a translator that erases what would fault (D2: what means
something is rewritten or the class refused); Acme::Parataxis's swapping
of perl's interpreter stacks for the bridge (it depends on perl's
internals holding still; `briefs/interop/`). Not decided, and step 18c's
to propose: XS or a C ABI with FFI, and the rest of its "Open".

**D344. Step 18a: a program's own files are found by `-I`, `use Name;`
stands at the top, a cycle is refused and a file names only what it
uses, and there are no imports and no core modules yet.** *(Stevan,
2026-12-02: "as recommended", to five questions put with a
recommendation each.)* (1) `curlyc -I DIR`, as `perl -I`, and no
directory by default, perl's `@INC` having no `.` (T847). Rejected: `use
lib 'lib'`, which perl reads against the working directory as the program
runs and a compiler would read as it compiles; `FindBin`, which needs a
package variable. (2) `use Name;` only at the top of a file, among the
pragmas: perl runs a module's statements at the `use`, before the first
statement of the file that says it wherever in the file it is written
(T848, T849), and at the top that is what the page says. (3) A cycle of
`use` is refused, and a file names only the packages and classes of the
files it uses itself: in perl a file's subs do not exist while a file it
uses is still running, and a closed world would have them (T850, T858,
T859). Fair to revisit if ports want classes that name each other across
files: the other way is a cycle allowed where its modules hold
declarations alone. (4) No imports in 18a: `Name::f(...)` and
`Name->new`. Left to 18d: `builtin::export_lexically`, in one spelling.
Rejected: `Exporter` and `our @EXPORT_OK`, which take a package variable
back (D19). (5) `List::Util`, `Scalar::Util`, `POSIX` and `constant` are
left to 18d and step 23. The step is cut in two, 18a and 18d.

**D345. `use open` is said by every file of a program or by none, above
a file's first `use Name;`.** *(Stevan, 2026-12-02: "as recommended";
found by the review of 18a's proposal, T862 and T863.)* To perl the
layer of the standard streams is on from where the line is compiled, for
every file after it, so a module used above the line prints its `é` as
one byte and the main file its own as two; and an `open()`'s layer is
that of the file the `open` is written in. With the line in every file
and above every `use`, the runtime's one flag, set before the first
statement of the first file to run, is perl's answer everywhere.
Rejected: perl's own rule, the flag set at the line's place in the order
of loading and each handle carrying its file's layer (it takes more
programs, and puts state on every handle for a program that mixes the
two, which is an accident more often than a wish).

**D346. What the build of 18a chose where the proposal left room.**
*(The builder's recommendations, under Stevan's standing instruction of
2026-11-27; confirmed by Stevan, 2026-12-02: "D346 is fine".)* (a) A fault of an `-I` directory, as it
is written or for what it holds (T866 to T869), is a refusal at the main
file's first line, `FILE:1:1:`, exit 1: it is the program as it is set
up that is refused, and a test can hold it; an `-I` that is no directory is refused too, where perl passes over it. (b) T861 is T407's refusal
with whole names: a sub `Point` of package `Geo` is the sub
`Geo::Point`, and a class or role of that name is refused beside it. A
*package* `Geo::Point` beside it is not refused: `Geo::Point::f(...)`
and `Geo::Point(...)` are told apart by perl as by the parser. (c)
`__PACKAGE__->m` is refused, and not read as `Name->m`: `__CLASS__` and
the name say both things it could mean. `__PACKAGE__` before `=>` and
alone in a subscript is the string, as perl has it and as `__FILE__`
is. (d) `use Name;` asks nothing of the name but capitals: a name perl
holds is refused as a `package` line's (T873) and found as an `-I`
directory's file (T868), which covers what the proposal's rule for the
`use` line did. (e) A module's variables that no sub names are let go
when its statements end (T872), and nothing is collected then: the next
`open` collects first (T700), and no other way to see an open file is in
the language until 21c. A read handle let go this way is D279's fault
in a later message with no newline, as one let go at a block's end is.
(f) A test with modules is not given to `perl -c`, which runs their
statements: the oracle runs it with perl's own warnings marked, and
takes perl's word that it did not compile from what perl says (T870's
finding 15). A module with `:repr` is not refereed: the translation
takes one file. (g) An existing message was untrue and is left: `1;` is
refused as "perl warns that it is useless", and perl warns of no `1;` or
`0;` anywhere (T871); the refusal stands, a statement that does nothing,
and its words are for whoever next touches D15's list; the same goes
for a module's last `0;` or `"true";`. (h) After the review of the build
(T876 to T878): no sub of a package is named as a class or a role of
the program; the preamble's list has what perl looks for and does not
find, and each file's `.pmc`; the thousandth `use` inside a `use` is
refused. A `return` at a module's top level stays refused, and its
message says what perl does there.

**D347. Imports wait until after the types; the grey-static ports stay
one file each; a set of libraries is thought about when the language is
nearer done.** *(Stevan, 2026-12-02: "Lets move imports to a later step,
perhaps after the types"; "Leave the grey-static ports as they are, they
are parts of the decisions... We can think about a batteries included
set of libraries once the language is closer to done (and probably
after types)".)* Step 18d, imports and perl's own modules (`List::Util`,
`Scalar::Util`, `POSIX`, `constant`), is proposed no sooner than steps 25
and 26 are built: until then a sub of another file is called by its
whole name (D344.4). The ports of `examples/` are what `BENDS.md` and
the decisions that cite them describe, and are not split into the files
they came from now that modules are built. Which libraries the language
ships with is a question for later, with step 23's prelude, and no step
yet. Rejected for now: `builtin::export_lexically` in one spelling, next
(18a's outline of 18d, which stands as the outline).

**D348. What the fuzzer of modules found: two refusals.** *(Stevan,
2026-12-02: "Both should be refused. The first (a) is probably a
mistake, and the second (b) is a bad use of roles, so we should reject
it." The builder had refused both and asked whether the roles perl
should be mended for the second.)* (a) `__PACKAGE__` at the top level of
a module with no package line is refused (T879): perl compiles such a
file in the package of the `use` that first loads it, so the name is the
using file's, and which file that is depends on the order of loading. A
program that says it there has most likely left its package line out.
Rejected: perl's answer, worked out by the loader. In a class, a role or
a package block of such a module the name is theirs, as it was. (b) A
class that does a role of another file is refused when the role's fields
stand after other fields in the class, a parent's or an earlier role's,
and the role's code reads a variable of its own file (T880). The roles
perl compiles the role's code again for such a class and has lost the
file's variables by then: it warns `Variable "$count" is not available`
and reads undef, where the same program in one file reads the variable.
A role that keeps state in its file's variables and is spread over
classes of other files is a bad use of a role, and the refusal is the
answer, not a stand-in for one. Rejected: mending the roles perl so
that the recompiled method keeps its file's variables (the builder's
question; the shape is not one to make work). What stays in, because the
roles perl gets it right: such a role done first in the class, and a
role that reads the variable through a sub of its file. The refusal is
kept this narrow (Stevan, 2026-12-02: "lets keep it narrow"); rejected,
a refusal of any role that reads its file's variables when a class of
another file does it.

**D349. Imports are looked at again, sooner than D347 said: step 18d is
the next to propose, if only so that a Test module can be written.**
*(Stevan, 2026-12-02, the same day as D347: "I think we should revisit
18c (imports) if only so that we can write a Test module. Make a note of
that for the next session." He said 18c; imports are 18d, and 18c is
Curly modules used from Perl.)* A module of tests wants its subs by
their bare names, `ok(...)`, `is(...)`, in every file that uses it, and
18a gives only `Test::ok(...)`. So 18d is proposed next, with that as
its worked example and its measure: the least of imports that lets a
Test module be written and used, with options and a recommendation, and
reviewed before it is built. D347's other parts stand: the grey-static
ports stay as they are, and a set of libraries is for later. Not
decided: the mechanism (18a's outline has `builtin::export_lexically` in
one spelling, which warns `experimental` at each call and would bring
`no warnings 'experimental::builtin'` into D16), and whether perl's own
modules come with it or stay with step 23.

**D350. Imports: subs alone, lexical, named in a list on the `use`, and
marked `:export` where they are declared; perl referees it with a
variation of grey-static's `importer.pm`.** *(Stevan, 2026-12-02: "all
sub imports should be lexical, the perl oracle can use the 'importer.pm'
module in the grey-static repo (or a variation of it). As for how to tag
something for export, perhaps we should introduce an :export attribute,
which could also be implemented in perl. Classes should always be
visible, as in Perl, so this would only cover exported subs"; and "as
recommended for all three" to the three questions below.)* A module
marks a sub `sub ok :export ($t, $name) { ... }`, and a file that says
`use Test qw(ok is);` calls them by their bare names from there to its
end, in every package and class of the file and in no other file. A
class is named by every file that uses its file, as at 18a, and is never
in a list. Stock perl refuses the attribute (`Invalid CODE attribute:
export`), so a program with it has a referee, as `:repr` and a role
have: `t/oracle/importer.pm`, which the oracle loads with `-Mimporter`.
It records each `:export` sub, gives the sub's package an `import` that
calls `builtin::export_lexically`, and takes `export` out of the
attributes before perl's own check, which would warn `CODE package
attribute may clash with future reserved word: export`. The three
questions: (1) the spelling where a module is used is `use Test qw(ok
is);`, what a Perl programmer writes. Rejected: grey-static's `use
importer 'Test' => qw(ok is);`, which is lexical in a stock perl for
perl's own modules too; so when the core modules come, `use List::Util
qw(sum);` is a package import in perl and lexical here, and that step
answers for the difference (a sub imported into a class is a method of
it in perl). (2) `use Test;` with no list imports nothing, as at 18a.
Rejected: everything marked, with which a module that gains an export
could clash with a sub of a file that uses it. (3) `:export` in a class
or a role, and in a package that has a class's name, is refused for now:
in perl such a sub is a method of the class as well (`Opt->Some`).
Rejected, and fair to revisit when a port wants `Some` beside `class
Option`: allowing it and refusing the call as a method. Also rejected:
`:Export`, which perl does not warn of, and `no warnings 'reserved'` in
D16; `builtin::export_lexically` written out in a `sub import` (18a's
outline), which warns `experimental` in the program's own file. What the
build refuses, each from a program run under perl, is in the step's
proposal (`PLAN.md`, "18d"). After the review (T888 to T890): no sub is
called `_`, which perl keeps in `main` whatever package it is written
in, and which ran WRONG at 18a (the builder's refusal, under "never
WRONG"; Stevan's to overturn); the referee loads no module as the
program compiles; and a name imported twice is quiet by the referee's
own `no warnings 'shadow'`, as in grey-static's, where perl's
`export_lexically` warns that the second masks the first.

**D351. Step 20 is cut in three, 20a `tr`, 20b `split`, 20c `s///`, and
`qr` waits for a 20d.** *(Stevan, 2026-12-03: "I accept all your
recommendations, record them and build 20a", on the proposal of the same
day as its review amended it, `PLAN.md` step 20; Q1. D351 to D361 are
its eleven questions.)* Each part is green and committed before the next:
20a needs no matcher and settles the place and the store; 20b is on the
matcher; 20c is the loop the generated code drives, `$1` in the
replacement and `/e`. **20d, outlined and not proposed**, is `qr`,
`\Q$x\E` in a pattern, named captures and `%+`: the parts that make a
pattern as the program runs or need a new kind of value. A `qr` put into
another pattern goes in as text, its backreferences renumbered (T909), so
it is not a program run inside another. Rejected: step 20 whole (too
large to review at once, as D225 found of 19); `qr` now (of the 11 census
probes with one, 9 wait for something else refused).

**D352. In a replacement, `$1` to `$9`, `${1}` to `${9}` and `$&` are
the match being replaced; `$1` stays out everywhere else.** *(Stevan,
2026-12-03, Q2 as recommended; the other half of DESIGN's open item 11.)*
A replacement runs once a match, and perl's `$1` there is always that
match's (T898), so D228's fear, `$1` outliving its block and a failed
match keeping the last one's, cannot be seen from inside one, **but for a
sub made inside an `/e`**, which reads `$1` when it is called, from
whatever match is current then (T926, found by the review): so no `sub {
}` in an `/e`. A group past the pattern's is refused, and one that took
no part is undef, which a string faults on. Refused in a replacement:
`$10` and up; `$0` and `${0}`, the program's name to perl (T932); `\1` to
`\9`, the group to perl where a string has a character (T933); `[`, `{`,
`->[` and `->{` hard after `$1` to `$9` or `$&`, an element of perl's
`@1` or `%1` (T931, as T689 for `$!`; `\[` and `${1}[` write the text); a
backslash before a bracket of the replacement's own delimiter, which perl
takes off before it interpolates (T929, D131's rule); and any change of
`$1` or its kin, read-only to perl (T934). Rejected: no captures in a
replacement (half the `s///` in the census and the examples use one);
named captures only (20d's, and not how Perl is written); `` $` `` and
`$'` (one probe; when a program asks); `$1` after the match (T554 stands).

**D353. `s///e` is in, as one expression.** *(Stevan, 2026-12-03, Q3
as recommended. It moves `SURFACE.md`'s row of `s///e` from Cut to In, a
row with no decision behind it.)* The replacement is code either way once
the generated code drives the loop (D83), so `/e` costs the parser
alone. The expression has D352's names, is worked out where one value is
wanted and made a string as `.` makes one; it may call subs and read the
place, which holds its old value until the end (T900). It may not hold a
match, an `s///`, a `split` or a `tr` of its own (T899), change the place
or what it names (D76, T900), or make a sub (T926). Its text is read as
perl reads it: a bracketed part's end found by counting brackets in the
raw text, quotes and comments unseen (T936), and a backslash before the
delimiter taken off before the code is read, every other kept (T930).
`/ee` stays cut, a string `eval` (D20). Rejected: cut (`s/(\d+)/$1 *
2/ge` would be a loop of `index` and `substr`; 8 probes use `/e`); a block
of statements (perl warns of one before the last only when it does
nothing, so refusing `;` is a choice; `my` would be a declaration inside
an expression).

**D354. What may stand left of `=~` before an `s///` or a `tr` that
changes: a place.** *(Stevan, 2026-12-03, Q4 as recommended.)* A scalar
variable; an element, by name or through a chain of references; the
scalar through a reference (`$$r`, `$r->$*`); or one of those assigned in
brackets, `(my $t = $s) =~ tr/a-z/A-Z/;`. Its indexes and keys, and the
calls in them, are worked out once, before anything else of the
operator, and the store goes to that element (T928). Its value is made a
string as `=~` makes one (D48, D112, D36). Under `/r`, and for a count
(`tr` with an empty replacement and neither `/d` nor `/s`, T904), any one
value. Rejected: a scalar variable alone, as `chomp` has it (D130), since
`$h{$k} =~ s///` and `$row->[0] =~ tr///` are everywhere; `substr`
(D254); a list.

**D355. `s///` and a changing `tr` are expressions, each a change of
its place.** *(Stevan, 2026-12-03, Q5 as recommended.)* They have values
and stand where a value does, and the checker counts each as a change of
its place, as an assignment is counted (D69, D76): what perl would read
late is refused (T905), the rest agrees. A value nothing takes, `s///r`,
`tr///r` or a count alone, is refused as any statement that only has a
value (T921). `!~` with either is refused: perl makes the change and turns
its count round, and under `/r` does not compile (T935). So is `**` after
either, which binds tighter (T918, as T561). Rejected: a statement of its
own, as `chomp` is (D130), which loses `if ($s =~ s/^-//)` and `my $n =
($s =~ tr/a//)` to save machinery that exists.

**D356. A string as `split`'s pattern: one space is awk's way, and a
string with no character a pattern reads is that pattern.** *(Stevan,
2026-12-03, Q6 as recommended.)* `split ' '`, `split "\x20"`, `split q(
)` are awk's way, as perl decides it on the compiled pattern (T893);
`split ","`, `split "::"`, `split "\t"` are the patterns of their
characters; any string with one of `\ ^ $ . | ? * + ( ) [ {` is refused,
perl taking it for a pattern (`split "."` gives nothing, E24-split-dot).
Rejected: `/.../` alone; every string, as perl; a string in a variable
(D229).

**D357. `split`'s limit is an Int, and the unseen limit is perl's.**
*(Stevan, 2026-12-03, Q7 as recommended.)* A limit that is not an Int is
a fault, where perl truncates `"2.7"` and `2.7` in silence (T908). When
the right side of a list assignment is the `split` itself, in any
brackets, and its left a list in brackets of scalars (variables,
elements, `undef`) with no array, hash or slice among them, a `split`
with no limit or a written `0` is given one more than the number of
scalars (T891, T919). A limit made of constants that is not a number
written out (`1 - 1`, `-0`) is refused: perl folds it to 0 for the unseen
limit (T916). Rejected: perl's truncation; refusing the commonest line
there is, `my ($k, $v) = split /=/, $pair;`.

**D358. `tr`'s lists, and what is refused in them.** *(Stevan,
2026-12-03, Q8 as recommended, with the review's additions.)* Characters,
ranges upward, the escapes a double-quoted string has for characters,
and a backslash before `-`, `\` or the delimiter; a `-` first or last is
itself, and only a `-` written as itself makes a range (T917). Refused:
an unescaped `$` or `@` (perl takes them as characters, T902); an escape
perl does not know there, the case escapes `\U \L \u \l \Q \E \F` among
them (T902, T920); a `-` hard after a range unless it is last (T920); a
range downward (T907); a replacement longer than the search list, and
`/d` with a written replacement exactly as long (perl warns, T907, T922);
under `/c` a replacement of more than one character, and with `/d` any
(perl maps by places in the complement, T903, T913); a table that makes a
character below U+0100 one past U+00FF without `/c`, which perl 5.42
answers by how it holds the string when the crossing comes by the
replacement's last repeated or under `/s` (T910: refused whichever way
it comes, one rule blunter than the bug, as D239 was for T569); and a
written replacement that maps every character to itself (`tr/0-9/0-9/`:
write `tr/0-9//`), so that every `tr` that needs a place can store
(T911). What is not a count stores its string whenever the string is not
empty, changed or not, as perl makes the place a string (T911). Rejected:
perl's whole `/c` table; `$` and `@` as characters.

**D359. Where one value is wanted: `s///` its count or false, `tr` its
count, `split` how many values, but not a `split` that captures.**
*(Stevan, 2026-12-03, Q9 as recommended.)* perl's answer in each, and for
`split` the count of its list's values, captures among them (T923; D84's
choice for `map` and `grep`). A `split` whose pattern has a capturing
group is refused there, perl 5.42's count taking a group a quantifier
gave back for one that holds something (T912). Rejected: refusing every
`split` where one value is wanted.

**D360. `$_` and a loop's variable stay read-only for `s///` and `tr`.**
*(Stevan, 2026-12-03, Q10 as recommended; it answers what
`DIFFERENCES.md` called "the largest open question for the feel".)* D17
stands: `s///` and a changing `tr` on them are refused, with a message
that says `/r` and `map`. `s/a/b/` and `tr/a//` alone are of `$_`
(D330), so only `/r` and a count stand there. Rejected: a loop variable
writable by `s///` alone (the loop walks copies, D77 and D80; a new
meaning, and a proposal of its own if ever).

**D361. The refusal of a statement that only has a value says what perl
does.** *(Stevan, 2026-12-03, Q11 as recommended; T938, found by the
review of step 20.)* `1 while COND;` and a lone `"x" =~ /x/;` were
refused with "perl warns that it is useless", and perl is silent of the
constants 0 and 1 and of a match alone. The refusal stays, with true
words where perl says nothing, and `while (COND) { }` named; mended with
20c, where `1 while $n =~ s/.../$1,$2/;` will be met. Rejected: taking
`1 while COND;` (one more shape of statement, for what `while (COND) { }`
says as well); leaving the words.

**D362. What the build of 20a chose where D351 to D361 left room.**
*(The builder's defaults, 2026-12-03, building 20a at Stevan's word;
each his to overturn.)* (1) A bracketed assignment on the left of a `tr`
that changes is to a scalar variable or a `my`, with any assigning
operator, or to an element or the scalar through a reference with `=`
alone: `($a[0] .= "x") =~ tr/a/b/` is refused, "make the assignment a
statement of its own first", since the element would otherwise be worked
out once for the `.=` and again for the `tr` (T928), and the generator
keeps one way of working an element out. (2) The `my` of `(my $t = $s)
=~ tr/.../.../` stands where a statement begins, as every `my` does:
`my $c = (my $u = $t) =~ tr/a/b/;` stays refused by that older rule.
(3) A `tr///r` alone as a statement after a bracketed assignment, `(my
$w = $s) =~ tr/a/b/r;`, is refused, nothing taking the new string, with
words that say perl is silent of it (D361: perl warns only when nothing
else is done; found by the census, son-audit/y/yl32.pl). (4) A `tr` that
changes stores the empty string too, where perl returns before it: no
program sees the difference, but on an element of an array a `foreach` is
over it is D80's fault. (5) The count is a walk of the old string of its
own, before the new string is made: nothing a program sees.

**D363. What the build of 20b chose where D356, D357 and D359 left
room.** *(The builder's defaults, 2026-12-03, building 20b at Stevan's
word; each his to overturn.)* (1) After `split`'s pattern stands a comma
or the end, and nothing else: to perl the first argument is an
expression, and `split "," . "", $s` splits on what the concatenation
makes as the program runs, where reading the string alone split `$_`
and joined its count (T939, found writing 20b's refusals; never WRONG in
a program, the build refusing it before any ran). (2) A limit "written
out" is an integer literal, in any base, or `-` and a literal that is not
0; a string, a float or anything else made of constants is refused there
("write the number"), which D357 had as a fault for what is not an Int:
the refusal comes first, perl folding each, and the fault stays for a
limit that is a variable. (3) A sub that gives back a `split`, alone or
as an arm of `? :` or after `|| && //`, gives a list: its fields to a
caller that wants a list, how many to one that wants one value; given
back with a pattern that captures to a caller that wants one value, it
is the fault D359's refusal is for, where it can only be known as the
program runs. (4) A string as the pattern is matched character for
character, so that `split "}"` and `split "]"`, which perl takes as
themselves, are not the pattern's refusals; the empty string is `//`.
(5) `split` reads `$_` with the words "split with no string" when a
pattern is written and "split with no argument" when it stands alone.

**D364. What the build of 20c chose where D352 to D355 and D361 left
room, and two places where it refuses more than D353 agreed.** *(The
builder's defaults, 2026-12-03, building 20c at Stevan's word; each his to
overturn, (4) and (5) first.)* (1) Every match is found before any
replacement is worked out, in one run of the matcher over the string, and
their bounds kept in a list a slot holds: the string is the same
throughout (T900) and nothing the replacement does can change it (D353),
so no program sees the order, and the matcher's memory (D240) and its
limit (D244) are the whole substitution's, as they are a list `/g`'s. (2)
An element on the left is read, not made, its index's value kept, and
stored through that index only when something was replaced: an `s///`
that replaces nothing is no change of an array a `foreach` is over
(T906), where a `tr`, which always stores (T911), makes the element
first. (3) In a replacement's text a key or an index may be `$1` to `$9`
or `$&`, as it may be a scalar variable (D99, D91): `s/(\w+)/$h{$1}/g`.
(4) A backslash before the delimiter in an `/e` replacement's code is
refused, where D353 had perl's rule, the backslash taken away before the
code is read (T930): the lexer reads the code where it stands in the
file. Lifting it means reading the code from a copy, with every position
mapped back. (5) A `split` or a `tr` in an `/e` replacement stays refused,
as D353 agreed, but D353's reason, that perl sets `$1` from it for the
rest of the replacement (T899), holds for a match and an `s///` only:
perl runs a `split` and a `tr` there without touching `$1`
(20c-e-split-tr). Their refusal says only that the replacement's one
expression holds no pattern operator of its own; taking them in is
Stevan's call. (6) D361's words: perl is silent of a statement that is
the constant 0 or 1, however written (`1.0`, `0x1`, `-0`, `(1)`), what
`!` makes of a constant, a match (not `!~`), `undef` and `()`, and says
"perl is silent of ..." for those, naming `while (COND) { }` under a
modifier; of the rest perl warns, and the words say so (20c-silent).
(7) `/ee` is refused as the lexer reads the flags, before the code: perl
reads `s/x/y/ee`'s code, `y`, as a `tr`. An `/e` replacement with nothing
in it is refused (perl takes it for undef, and warns); so are `;`, a
comma, a `my` and a heredoc in one. (8) `s///r` alone after a bracketed
assignment, `(my $w = $s) =~ s/a/b/r;`, is refused saying perl warns, as
it does there, where of `tr///r` it is silent (D362's (3); 20c-void-r).
(9) A slash after a `tr`, and after an `/e`'s code, is a division, as
after any value: `$s =~ tr/a// / 2` was refused as a pattern that never
ends (T940, found building 20c). (10) Anything that would change `$1`
and its kin, `=`, an assigning operator, `++` or `--`, is refused naming
T934; `chop($1)` and `\$1` are refused by the older rules of `chop`
(D130) and of `\` (D110).

**D365. A type is written before its variable, and a return's type
after the signature with `returns` (step 25, Q1).** *(Stevan,
2026-12-03: "I am content with (a)".)* `my Int $n = 0;`, `my (Int $a,
Str $b) = ...`, `for my Int $i (...)`, `field Int $n :param;`, `sub
f(Int $x, Str $s = "a") returns Int { }`, `method m returns Str { }`,
and the same on an anonymous sub. It is perl's own place for a type
(`my Dog $spot`) and Perl 6's, and in each place perl allows only a
sigil or a brace, so a word there is a type and the parser guesses
nothing; every form but `my CLASS $x` and `for my CLASS $x` of a class
that exists dies as perl compiles it, and those two mean the same
(`PLAN-ARCHIVE.md`, "25: the proposal", the table, each row run). **Erasure is
deletion**: `curlyc --erase` makes each character of an annotation a
blank, but a newline, which it keeps (T944); a type has no comment in
it; a class's name is erased as any type is (T945). Two rules stand
over the whole step: a type refuses or faults and does nothing else,
so a program and its erasure print the same until a type stops it;
and a program with no annotation compiles to what it did. Rejected:
the type after a colon, as TypeScript (`my $n : Int` is an attribute
to perl, and the language has attributes there); types in comments
(nothing to erase, and a second language in the margins); Perl 6's
`-->` in the signature for the return, which is Perl already (T941:
`sub f($a, $b = $a --> 3)` prints `4 1`). perl's own list form, `my
Dog ($a, $b)`, is refused for this one's.

**D366. The types of 25a: `Int <: Num <: Str`, `Bool` beside them,
`Any` above all, `Maybe[T]`, `ArrayRef`, `HashRef`, `CodeRef`, and
the name of any class or role (step 25, Q2).** *(Stevan, 2026-12-03:
"I am content with the names, Bool beside Str, and Any is fine".)* A
class is under its parents and the roles it does; `T <: Maybe[T]`;
`ArrayRef`, `HashRef` and `CodeRef` say nothing of what is in them.
**`Bool` is not under `Str`**: a judgement, not a finding, since
nothing is converted (D367) and under would be sound; `my Str $s =
($a == $b)` is more likely a mistake, and the price is that `my Bool
$ok = 1;` is refused. **One top, `Any`**, every scalar value, written
or left unwritten: Chalk keeps `Unknown` apart from `Scalar` because
it infers, and nothing is inferred for a variable here. **A class, a
role or a package is not named** `Int`, `Num`, `Str`, `Bool`, `Any`,
`Maybe`, `ArrayRef`, `HashRef` or `CodeRef` (T946: `package Int { }`
is accepted until this step, and makes `my Int $x` Perl unerased); a
sub, a method or a key may be, the names being no reserved words. A
class's name is tested as `isa` tests it, and an instance of a class
with a representation is of its class and, for `:repr(ARRAY)`,
`:repr(HASH)` and `:repr(CODE)`, an `ArrayRef`, a `HashRef` or a
`CodeRef` too (T954; the builder's recommendation, put to Stevan and
not answered apart, his to overturn). Left out: what is in a
container (25b), a sub's own type (25c), a handle, a reference to a
scalar, and everything of Chalk's lattice that was cut here. Rejected:
`Bool` under `Str`; two tops.

**D367. A type is the value's tag (step 25, Q3).** *(Stevan,
2026-12-03: "This is good with me".)* `Int` is the runtime's Int;
`Num` an Int or a Num; `Str` either or a string; `Bool` a Bool;
`Maybe[T]` a `T` or undef. Nothing is converted on the way into a
typed place. So `my Int $n = "42";` is refused, `my Int $n = 10 / 2;`
compiles and faults as it runs (`/` gives a Num, as perl's own flags
say, by `B`), and `int(10 / 2)` is the Int 5; a 5 that came from a
division and reaches an `Int` through untyped code faults, where no
Perl program could tell it from an integer. That is the price, and it
is what lets step 26 keep an `Int` in an `int64_t`. Rejected: Chalk's
membership by value, the string `"42"` an `Int` because it goes to a
number and back unchanged (each test a parse, and a variable's type
then says nothing of how it is held); a type that converts what it is
given (against D365's second rule, and WRONG by D36, a whole Num of
10^15 made an Int printing otherwise).

**D368. A subtype is accepted, an `Any` and a `Num` into an `Int` are
tested as the program runs, and anything else is refused (step 25,
Q4).** *(Stevan, 2026-12-03: "(a) is good".)* Every expression has a
type the checker works out from the tree: a literal's, an operator's
or builtin's result, a typed variable's, a typed sub's return,
`Class->new`'s, and `Any` for everything else (a variable with no
annotation, an element, a call of an untyped sub, a method call). The
places are a `my`, an assignment, a parameter, a `returns` and a
field. A test that fails is a fault naming both types. `Num` into
`Int` is tested and not refused because it has no other spelling:
`int` and `abs` give a Num past the Ints (T947), so their rows are
`Num`. After the review (T942 to T954), part of the decision: **a
parameter is tested in the sub as it is entered, and a `:param` field
as the object is made, whoever calls** (T952); **a typed variable is
written by `=`, by `OP=` (checked as `$v = $v OP e`), by `++` and
`--`, by a list assignment, and by a builtin whose row says what it
writes, and by nothing else** (T949, T950; `s///` and a changing
`tr`, which step 20 brought as this was agreed, are such builtins,
each writing a string: T955); **each typed target of a
list assignment, and each binding of a typed loop variable, is
tested, a missing value being undef** (T943); **a `returns` sub
returns one value wherever it is called**, each `return` in it having
an expression, a bare `return;` refused, a last statement that is an
expression a return of it, and the end reached otherwise a type's
fault (T943, T951); **no result type is a guess**: each row is read
from the runtime and held by running it, and a row may turn on its
arguments' types (T948, T953). `CURLY_TYPE_CHECK_ALL` tests every
typed place, proven or not, and `t/knobs.sh` sets it. The operators
are as they were: `$s + 1` of a `Str` compiles, and D15 faults it if
the string is no number; that is step 26's. Rejected: a test wherever
two types overlap (fewer refusals and more faults, when step 26 is to
turn faults into refusals); no tests, as TypeScript (an `Int` would be
a hope); making `int` fault past the Ints (it changes programs with no
annotation).

**D369. `Int` does not hold undef: a typed scalar that is no `Maybe`
has an initialiser, and a `Maybe[T]` becomes a `T` through `//`;
narrowing by flow is a later part (step 25, Q5).** *(Stevan,
2026-12-03: "(a) is good, lets pencil in the flow as a later part, I
think we will need it".)* `my Int $n;` is refused; `$m // 0` and `$m
// die "..."` are `Int`s; nothing follows an `if (defined $m)` in
25a. **A typed variable of the file, read in a named sub or a method,
is tested there as an `Any` is** (T942, found by both readers of the
review): such a sub can be called before the `my` has run, and perl
hands it undef. What it costs until the flow comes: `while (my Str
$line = <STDIN>)` must be `Maybe[Str]`, and is no `Str` inside its
own loop. Narrowing by flow is 25d (D372). Rejected: no `Maybe` in
25a (it leaves out every "found or not" return).

**D370. `\` of a typed scalar is refused: a `my`, a parameter or a
field (step 25, Q6).** *(Stevan, 2026-12-03: "(a) is good".)* A
reference is a way for untyped code to write a typed variable unseen
(T954: each of the three can be written through today). A closure
over one is fine, its writes being in the source. Every other alias
is closed already (a loop's variable, `$_` and `$a` are read-only,
D110). Rejected: a cell that carries its type and tests each write
through a reference (sound, general, and a cost on every cell; cheap
to add if 25b gives containers the like, and loosening a refusal
breaks no program); allowed and unchecked.

**D371. A file with annotations is a `.pl` file, and perl referees it
through the erasure, held by five checks (step 25, Q7).** *(Stevan,
2026-12-03: "(a) is good".)* It closes D32's and `DESIGN.md`'s open
item. (1) `t/checks.py`, not the compiler, holds `erase(P)` to `P`:
they differ only where the one is blank and the other matches the
grammar of a type. (2) perl runs `erase(P)`, and that is a `same`
test's `.expected` (D7 stands on check 1). (3) The compiler compiles
`erase(P)` too, and prints what `P` prints. (4) `--erase` of a file
with no annotation is the file, over every test, example, benchmark
and probe. (5) Where perl compiles `P` unerased, it prints of it what
it prints of `erase(P)`. No check reads perl's words on an unerased
file: stock perl 5.42.0 dies of a signal on one (T945). The `same`
tests prove the erasure; the tables of refusals and of type faults
prove the types. What it costs, and the review counted: the name no
longer says what perl can take, so the oracle, `differences`, the
census, the benchmarks, the guts, the claims, the fuzzer, a test's
modules and the referee of representations each erase first.
Rejected: a new extension (honest about what is Perl, and each of
those tools would read the name; two kinds of file, and a rename at a
program's first type).

**D372. Step 25 is four parts: 25a, then 25b, 25c, 25d (step 25,
Q8).** *(Stevan, 2026-12-03: "25a is good, order as you suggest".)*
**25a**: D365 to D371, scalars, parameters, returns and fields.
**25b**: what is in a container (`my Int @a`, `ArrayRef[Int]`),
which turns on whether a container carries its element type and tests
each write, or each read into a typed place is tested and the
annotation promises nothing; proposed after 25a, with numbers.
**25c**: a method call through a typed receiver, an override held to
what it overrides, a role's required method with types, a type for a
sub. **25d**: narrowing by flow (D369). Each is proposed when its
turn comes. Building 25a waits for Stevan's word.

**D373. 25a as built: what D365 to D372 left to the build.** *(The
builder's choices, under Stevan's "go ahead and build 25a", 2026-12-03;
his to overturn. Each is the simpler of what the decisions allowed.)*
(1) **What a sub with `returns` gives back is tested in one place, as
it leaves**, the C's one way out of the sub, for every `return`, a last
expression and the end alike, and counted there: so `return helper($x);`
hands the caller's context on as it always did (rule 2 of D365), and is
a fault only when what came back is not one value of the type. A call
for nothing is asked nothing. Only a list written out, an array or a
slice is refused as it compiles; `return $s =~ /x/;` is left to run,
and faults where a list is wanted of it. (2) **A typed variable of the
file read in a named sub reads as `Any`** (D369's "tested there"): the
test is where the value next enters a typed place, which is all "typed"
means of a value. A variable of a named sub's own, read in a sub with
no name inside it, keeps its type. (3) **A `Num` into a `Maybe[Int]` is
tested**, as into an `Int`. (4) **A call's arguments are held to the
sub's types where the call is written** when the sub is called by name
and each argument up to it is one plain value (a literal, a variable,
an operator's result): `f("three")` of `sub f(Int $x)` is refused. Any
other call is left to the sub, which tests every time (D368, T952). (5)
**`my Any $x` is a variable with no type**, checked that it is written
rightly and then left alone; `returns Any` still holds a sub to one
value. (6) **A type is written on one line**, which is how no comment
is inside one (D365); `returns` and its type may be lines apart, each
token blanked where it stands. (7) **`open` into a typed variable is
refused**: a handle has no type's name (D366), and the checker knows
one when it sees it. (8) **The faults' words**: `type: $n is Int, and
was given a Str`, the place and its type and what came, `the parameter
$n of f` and `the field $n of Point` for those; `type: f returns Int,
and gave back a Str`, or `gave back nothing`, or `one value, and gave
back 2`. A parameter's fault names the line of the call, as a wrong
count of arguments does. (9) **Every test the checker asks for is in
the C or the compiler stops**: the generator counts them, a typed place
with no test being one nothing guards. And under `CURLY_TYPE_CHECK_ALL`
(D368) a test the checker called proven is made too, and its failing is
`internal:`, exit 2, the compiler's bug: 72 breakages of the step were
run, and the rows that say more than the runtime does are caught by
that knob and by nothing else. (10) **The oracle chooses the files to
erase by its own reading**, a regular expression of where an annotation
stands, and `t/checks.py erasure` holds that reading and the parser to
each other over every Perl file of the tree, more than ten thousand: so a
program written before the types is never taken for an annotated one
(D365's third rule), and one the parser erases is never handed to perl
whole. (11) **A store through a typed variable that is undef is tested
where the runtime makes the container** (T956, the review of the build:
`my Maybe[Int] $m; $m->[0] = 1;` left an array's reference in a
`Maybe[Int]`, with nothing said): a fault there, and `my
Maybe[ArrayRef] $list; push @$list, 1;` as it was. Rejected: refusing `return CALL` in a sub with `returns` (it
would make a typed method that hands on another's value unwritable);
testing a parameter at the call alone (T952); a cast (a second
spelling, when an untyped variable is one already).

**D374. A container carries what its elements may be: a stamp, tested
at every store (step 25b, Q1).** *(Stevan, 2026-12-03: "(a) is good".)*
`my Int @a`, `my Str %h`, a slurpy `Int @rest`, `field Point @items`: a
hash's type is its values', its keys strings as they are. A scalar is
written only where the source names it, which is how 25a found its
writes (D368, D370); a container is handed about by reference, and
whoever holds one can put anything in it (`my $r = \@a; push @$r,
"four";`). So each array and hash has a stamp, none for one with no
type, and the runtime tests every element stored against it, whoever
stores and through whatever reference. **The stamp goes on as the block
is made**, where its scope is entered, not at the `my` (T959: a named
sub may have pushed to a file's array by then); it is never changed or
taken off, `@a = ()` and `undef @a` keep it, and a copy (`my @b =
@ints;`, `[@ints]`, `{%h}`) is a new container with none. What it
costs every program, annotated or not: a word or two in each array and
hash (D378), and a compare at each store; three runs over seven
benchmarks gave -1.0%, +1.3% and +0.3%, one program moving 15% either
way, so the time cannot be told from nothing on this machine and is
bounded at about 5% (`briefs/step25b/measure.py`). Rejected: the type
in the name alone, with `\@a` of a typed container refused as `\$n`
is (no change to the runtime, and a typed array could never go to a
sub by reference, nor `ArrayRef[Int]` exist); no test on a write and
one at each read into a typed place (a wrong `push` faults elsewhere,
later, and the annotation promises nothing, to a reader or to step
26).

**D375. An element of a typed container is of its type or undef,
always (step 25b, Q2).** *(Stevan, 2026-12-03: "(a) is good".)* The
stamp tests a value that is stored, and undef passes. A store past the
end, `$#a = N`, `undef $a[0]` and `OP=` are as they were. The
proposal's first answer made a hole a fault, and its review ended that
(T957, T962): `$count{$k}++` and `$a[$i] += $x` make their element,
undef, before the right side runs, and a `die` there, caught, leaves
it; and the arrays worth a type, a count by index, a memo, a sieve,
are filled out of order. `my Maybe[Int] @a` says nothing `my Int @a`
does not, and is refused. What it costs: step 26 cannot hold such an
array as bare `int64_t`s without also keeping which are there.
Rejected: no undef where the type does not hold it (sound only if
`OP=` of an element that is not there faults too, which stops
`$count{$k}++`).

**D376. A read of an element is a `Maybe[T]`, and one written at a
typed place is tested there, not refused (step 25b, Q3).** *(Stevan,
2026-12-03: "(a) is good".)* `$a[$i]`, `$h{$k}`, `pop`, `shift` and
`delete` of a container stamped `T`. `my Int $x = $a[$i];`, `my Int $y
= pop @a;` and `return $h{$k};` in a `returns Int` compile, and fault
if nothing was there, as an `Any` would. Through anything else the
read is a `Maybe[T]` like any other: `my Int $x = $c ? $a[5] : 0;` is
refused, and written `$a[5] // 0`. The first text called a read "a
`T`, tested where it reaches a typed place", and a `T` goes through
`?:` and `||` as proven, leaving undef in an `Int` with nothing said
(T958). Operators are no typed places (D368): `$total += $a[$i]` is
untouched. Rejected: a `Maybe[T]` with no exception (one rule fewer,
and a `//` at every read until 25d); `Any`, as an element is today (no
rule at all, and `my Bool $b = $ints[0];` is then a fault where this
refuses it).

**D377. An `ArrayRef[T]` or a `HashRef[T]` takes a container whose
stamp is `T`, exactly; and `[ ... ]` or `{ ... }` written at a typed
place is made with that stamp (step 25b, Q4).** *(Stevan, 2026-12-03:
"(a) is good".)* `total(\@ints)` of a `my Int @ints`, `my
ArrayRef[Int] $r = [1, 2, 3];` and `total([map { int($_) } @words])`
work, each element of the new array tested as it is stored. A
container with no stamp does not go in: `total(\@plain)` is a fault,
and `total([@plain])`, a copy made with the stamp, is how it is said.
An `Int` array is no `ArrayRef[Num]`, and a `my Square @sq` no
`ArrayRef[Shape]`: the type of a reference is the stamp of what it
points at, so what may be stored through it is known as the program
compiles, which is what step 26 needs of it. `\@ints` is an
`ArrayRef[Int]`. `ArrayRef[Any]` is `ArrayRef`, and asks nothing.
`@ARGV`, `%ENV` and an instance of a class with a representation have
no stamp. Rejected, after the review's case (T960, T961): adoption,
the first text's answer, a container with no stamp walked and stamped
where a typed place first sees it, and one stamped under `T` taken
(whether a program runs then turns on the order of two calls that
only read; an empty array is whoever's saw it first; a file with no
annotation faults at its own `push` because another file's sub once
looked at its array; and a store of `2.5` through an `ArrayRef[Num]`
of an `Int` array faults with every annotation satisfied, so no store
through a reference could ever lose its test); a walk each time and
no stamp (nothing at a distance, a walk at every call, and no promise
after it).

**D378. A class's or a role's name is an element's type (step 25b,
Q5).** *(Stevan, 2026-12-03: "(a) is good".)* `my Point @ps`,
`ArrayRef[Shape]`. An element of `my Shape @shapes` may be a `Square`,
tested as `isa` and `does` test; the stamp is `Shape`. So a stamp is a
mask of tags and a class, two words on every array and hash. Rejected:
the built-in names alone, at first (one word, and a typed program of
classes without its lists).

**D379. No type inside a type yet, and the compiler refuses a plain
value written where it cannot go (step 25b, Q6).** *(Stevan,
2026-12-03: "(a) for both is good".)* An element's type is one of
25a's: `my ArrayRef @rows` says each row is an array and nothing of
what is in it, and `ArrayRef[ArrayRef[Int]]` is refused by name. The
runtime tests every store (D374), so the compiler refuses nothing for
soundness' sake; it refuses, for the programmer, `push @ints, "x"`,
`$ints[0] = "x"`, `my Int @a = (1, "two")`, and a reference whose own
type cannot fit, `my ArrayRef[Int] $r = \@strs`: 25a's rule for a
list (D368, T943). A list from a call, a `map` or a `split` is the
runtime's: `my Int @n = split /,/, $line;` compiles and faults,
`split` giving strings. `scalar(@a)` and `$#a` are `Int`s; a slice,
`keys`, `values` and every other list is untyped. Rejected: nesting
now (a stamp that holds another, a store's test that walks it, and
D377's "exactly" made a comparison of shapes: a later part); types for
lists, a row for every list builtin and a `map`'s block typed (later,
if programs ask).

**D380. 25b is two parts, and its build is held by a test at every
read (step 25b, Q7).** *(Stevan, 2026-12-03: "two parts is good".)*
**25b-i**: named containers, `my T @a`, `my T %h`, a slurpy parameter,
a field: the stamp, the stores, the reads (D374 to D376, D378, D379).
**25b-ii**: `ArrayRef[T]` and `HashRef[T]` (D377). The runtime has 37
places that write an element, and they are not to be found by reading,
as 25a's writes were and three were missed: under
`CURLY_TYPE_CHECK_ALL` each read of an element of a stamped container
is tested against the stamp too, undef passing and a deleted pair's
slot skipped, and its failing is `internal:`, the runtime's bug; a
store the build missed shows the first time a test reads what it
wrote. Each place is broken on purpose besides; the build is reviewed
by a reader told to use the knob; and the whole suite is run under
gcc, clang and the sanitizers, the runtime's change being no one small
file this time. A typed slurpy parameter is stamped and then filled,
its fault naming the call's line; a fault at a store names the
container's type and what was given, `type: an element of an Int
array was given a Str`, and no variable, the container having perhaps
none. Building 25b-i waits for Stevan's word.

**D381. 25b-i as built: what D374 to D380 left to the build.** *(The
builder's choices, under Stevan's "Go", 2026-12-03; his to overturn.)*
(1) **Where the runtime holds a store to the stamp**: ten places, each
one that puts into a declared container a value another did not hold,
an element's store, a value appended, a list pushed, unshifted,
spliced in or assigned, the rest of a list assignment, a hash's value,
a list assigned to a hash, a slurpy hash. Not the lists the runtime
builds for itself, a range's, a repeat's, a sort's, a `reverse`'s, a
hash's keys and values: a list is no declared container, has no stamp,
and what is in it is held when it is assigned or pushed; the review of
the build read each against the generator and agreed. (2) **Under the
knob every read is held**, fifteen places, a slice's, a `delete`'s and
what `splice` takes out among them, which the review found the first
build had left (D380). (3) **`||` gives its left side only when it is
true, so never undef**: its row is `//`'s, the left less undef or the
right, and `my Str $name = $names[1] || "anon";` compiles. This
sharpens 25a's row (D368), where it was one operand or the other.
(4) **A type stands on the line of its variable**, as a type is on one
line (D365): `my Int` and `@a` on two lines is refused, of a scalar
too, so that no comment is between them and the oracle's own reading
of which files are annotated is the parser's (D371). (5) **What is no
object does no role and is of no class, to a type**: a stamp's test
and a typed scalar's ask `does` only of an object, where `does` itself
faults of anything else in words of its own. (6) **The faults' words**:
`type: an element of an Int array was given a Str`, `type: a value of
a Str hash was given an ArrayRef`; the type's name is read back from
the stamp, which holds no words. A typed slurpy parameter's fault
names the call's line. (7) **`my Maybe[Str] %h` is refused in the
lexer's words**, a `%` after a closing bracket being the operator to
it; `my Maybe[Int] @a` in D375's. (8) Four of 25a's tests, which held
that a type before an array, a hash, a slurpy parameter and an array
field was refused, are gone; their numbers are kept. Rejected: a test
at every place the runtime writes an element, the lists of its own
too (a compare in each for nothing that can be stamped; the knob's
reads are what would show a place wrongly left out).

**D382. 25b-ii as built: what D377 left to the build.** *(The
builder's choices, under Stevan's "Build step 25b-ii as agreed in
D377", 2026-12-04; his to overturn. Each is the simpler of what the
decisions allowed.)* (1) **Where `[ ... ]` or `{ ... }` is "written at
a typed place"**, and so made with its stamp: the right side of `=`,
`//=` and `||=` of a typed scalar; a parameter's and a field's
default; what a `return` gives, and the last expression, in a sub with
`returns`; and an argument of a sub called by name, each argument
before it one plain value, which is when the compiler knows the
parameter it reaches (D373.4). Parentheses round it change nothing.
Anywhere else it is made as it always was, with no stamp, and is a
fault where it reaches the typed place: through `?:`, `//` or `||`; in
a list assigned, `my (ArrayRef[Int] $a) = ([1]);`; and as an argument
of a method, of a call through a reference, or among the pairs of
`new`, whose parameters' types the compiler does not follow until 25c.
Such a program takes it into a typed variable first, or hands on
`\@typed`. (2) **What stands in the brackets** is an element's type
(D379): one of 25a's but a `Maybe`, an element being of its type or
undef already (D375), and but a typed reference, `ArrayRef[ArrayRef[Int]]`,
refused by name. `Maybe[ArrayRef[Int]]` is a type, undef or such a
reference: it puts no container's type inside another's. `my
ArrayRef[Int] @rows` is refused, D379's "an element's type is one of
25a's". (3) **A reference whose container's stamp is not known as the
program compiles**, an `ArrayRef`, a `HashRef`, an `Any`, is tested
where it reaches the typed place, as a `Num` into an `Int` is (D368);
`\@plain` of an array declared with no type is among them, a fault as
D377 has it, though the compiler could tell. One whose own type is
another, `my ArrayRef[Int] $r = \@strs`, is refused (D379), and at a
call by name too, `total(\@strs)`: `\@a` and `\%h` are one plain
value there, which 25a's rule of a call's arguments (D373.4) had not
counted, so `f(\@a)` of `sub f(Int $n)` is now refused where it was a
fault. (4) **An
element read through a typed reference, `$r->[0]`, is an `Any`**, as
through any reference, tested where it reaches a typed place; and a
plain value stored through one, `push @$r, "x"`, is the runtime's
fault and no refusal. The type of a reference is used where the
reference itself is handed about, which is all D377 asks; what is read
through it waits for the types to be put to work. (5) **The test** is
the reference's tag and the stamp of its container, its tags and its
class's or role's block, equal to the type's. A stamp is never changed
(D374), so a typed scalar that passed holds from then on; an instance
with a representation, `@ARGV` and `%ENV` have none, and fail. (6)
**The faults' words** say what the container given holds: `type: $r is
ArrayRef[Int], and was given an ArrayRef whose array has no type`, or
`an ArrayRef[Str]`. (7) **A store through an undef
`Maybe[ArrayRef[Int]]`** makes a container with no stamp, and is a
fault where the runtime makes it (T956's test, D373.11). `my
ArrayRef[Int] %rows` is refused in the lexer's words, as D381.7 has it
of a `Maybe`. (8) Nothing
of the runtime's blocks or stores changed: the stamp is 25b-i's, and a
test of a typed reference is three bits more in what a test is
handed. One of 25a's refusals, that `ArrayRef[Int]` had no meaning
yet, is gone, its number kept; two others' words moved. Rejected: a
stamp for a `[ ... ]` wherever a typed place can be reached through
`?:` or a list (a rule of reach for each operator, where a variable
says it); `new`'s pairs read for a typed field's (the one place of
these a typed program of classes will meet first: it is 25c's, with
the method call, and is the first thing to ask of it); element reads
through a typed reference given `Maybe[T]` (D376's rule again for each
way a reference is followed, and nothing sound turns on it); refusing
`\@plain` (D377 says fault, and one rule fewer).

**D383. A method call through a typed receiver has the type its
method declares (step 25c, Q1).** *(Stevan, 2026-12-04: "(a)", each
question put to him in turn, as the review amended them.)* A receiver
the checker has a class's or a role's name for: a variable declared
with one, read where 25a trusts it (D373.2); `Class->new(...)`; a call
whose `returns` names one; an element of a typed container; `$self`,
of the class its method is written in, and in a role's method of the
role. The type is that of the method the class ends with once its
roles are composed, `returns T` or `Any` for none; a role's is of the
method it gives or requires. A typed scalar field's reader is a method
of no parameters returning the field's type, and its writer one that
takes it and returns an `Any`; an array's or a hash's reader gives a
list and has no type (T965). `$self->SUPER::m`, `$self->&m` and
`NAME->m` of a class method name one sub exactly and have its type;
`$class->m` and `__CLASS__->m` are found as the program runs and stay
`Any` (T967). A receiver of any other type is left to the runtime.
The call is proven because D385 holds; under `CURLY_TYPE_CHECK_ALL`
it is tested where it is written, its failing `internal:`. Rejected:
the declared type tested at every call (no rule for overrides, and
step 26 promised nothing); `Any`, as it was.

**D384. A method the receiver's type does not have is refused, when
the type was written (step 25c, Q2).** *(Stevan, 2026-12-04: "(a)".)*
`$s->side` of a `my Shape $s`, `side` being `Square`'s alone: `Shape
has no method side`. Written: the receiver is a variable declared with
the type, a call whose `returns` names it, or an element of a
container declared with it. `$self`, and what `Class->new(...)` or
`__CLASS__->new` gives where it stands, are never refused this (T969):
nobody wrote their type, a method that calls `$self->area` for its
subclasses to supply is ordinary Perl, and a program with no
annotation compiles as it did. The program that means it goes through
a variable with no type until 25d narrows by `isa` and `does`. What it
costs: no type says "what I was called on", so `returns Shape { ...;
return $self }` ends a chain to a subclass's methods; such a method is
written with no `returns`. Rejected: leaving it, an `Any` and the
runtime's fault (a misspelt method is then caught only when no class
at all has the name).

**D385. A class keeps every declaration it is under, or is refused
(step 25c, Q3).** *(Stevan, 2026-12-04: "(a)".)* For every class, and
everything it is under, each class above it and each role it or one of
those does, a role's own roles among them: the method the class ends
with, for each name that one declares a type for, is held to that
declaration, whoever wrote the method: the class, a class above it, a
role, a field's reader or writer (T964 to T966). A role's own method
is held so to the roles it does. *What it returns*: the declared type
or one under it, by D366's and D377's relation unchanged; a method
with no `returns`, an array's or a hash's reader, or a writer keeps to
no declared return. *What it takes*: at each position where the
declaration has a typed scalar parameter, a scalar parameter of that
type, exactly; no name there, a slurpy across it, or no signature
does not keep to it; defaults and further parameters are free. Where
the declaration has no type the method is free: types may be added
below, never dropped or changed. The refusal names the class, the
method it ends with and where that came from, and the declaration.
The price: a class with no annotation stops compiling, until it says
the types too, when something above it gains a type on what it
overrides, and it may be a class with an empty block (T964). Rejected:
an override with no types taking the overridden's silently (it faults
at its own `return` for a type written in another file, T961's
shape); no rule and a look over every method a call can reach
(nothing refused, and whether a test is proven or a `[ ... ]` stamped
turns on code far from the call).

**D386. Arguments are held where a call through a typed receiver is
written, and so are `new`'s pairs (step 25c, Q4).** *(Stevan,
2026-12-04: "(a)".)* As a sub's called by name are (D373.4), each
argument before it being one plain value: a plain value that cannot
fit its parameter is refused, and a `[ ... ]` or `{ ... }` at a
parameter typed `ArrayRef[T]` is made with its stamp (D382.1's
remainder). For `NAME->new(key => VALUE, ...)`: a pair is held while
every argument before it is one plain value and its key is a word
before `=>` or a string with nothing interpolated (T968); the value is
held to the field whose `:param` the key is. A `//=` or `||=`
parameter or field is refused no plain value. `__CLASS__->new` and
`$class->new` are as they were. By D385 the parameter's type is the
same in every method the call can reach. Rejected: the stamp alone;
neither.

**D387. A `Maybe[C]` receiver's call is typed as `C`'s, and undef is
the fault it was (step 25c, Q5).** *(Stevan, 2026-12-04: "(a)".)*
`undef where an object is wanted`, as the program runs; D384 and D386
hold through it as through a `C`. Rejected: refusing it until written
through `//` (every linked list, until 25d).

**D388. A role's requirement may say what it returns, `method name
returns Str;`, and nothing of what it takes (step 25c, Q6).**
*(Stevan, 2026-12-04: "(a)".)* It erases to `method name ;`, which the
roles perl takes; a signature on a requirement it does not. Whatever
meets the requirement in a class is held to it by D385, and two roles
that require one name hold it to both. The oracle's own reading of
where an annotation stands learns `returns T;` (D371). Rejected: no
type on a requirement; the roles perl patched to take a signature
there (the referee changed for an annotation's sake).

**D389. A sub's own type, `CodeRef` with its insides, is not in 25c;
and 25c is one part (step 25c, Q7, Q8).** *(Stevan, 2026-12-04: "(a)",
and "Build it now".)* `CodeRef` says a value is a sub and nothing
more, and `$f->(...)` is an `Any`: a type for it wants a stamp on
every sub's block and a spelling the parser has not, for what no
program of the tree has asked; proposed on its own when one does.
D385 is held by a generated table, who gives a class its method
against who declares the type it is held to, each program refused or
run the same as perl under the knob, since the knob shows nothing of
a wrong refusal or a wrong stamp.

**D390. 25c as built: what D383 to D389 left to the build.** *(The
builder's choices, under Stevan's "Build it now", 2026-12-04; his to
overturn. Each is the simpler of what the decisions allowed.)* (1)
**The rule of D385 is checked of a class against its parent and the
roles it does itself**, their own roles among them, and of a role against
the roles it does: a type is only ever added or made narrower on the
way down, so what is further above the parent keeps to already. (2)
**`$self` has its class's type as a receiver and nowhere else**: `$self`
handed to a typed parameter, or stored in a typed variable, is the
`Any` it was and tested as the program runs, so that no method which
wrote nothing of `$self` is refused for it. In a role's method `$self`
is of the role, in the role as it stands and in each class it is
copied into. (3) **"Written", of D384**, is every receiver's type but
`$self`'s and what `NAME->new(...)` gives; the latter is still nobody's
writing when it comes through `?:` or `//`. (4) **A call's test under
the knob is made where one value is wanted of the call**; a call for a
list or for nothing has none. (5) **`NAME->m` of a class method has
its type when the resolver finds one sub for it**, and its parameters
are counted after the class. (6) **A writer's value is named as its
field is**, `the field $n of C`; a writer returns its object and to
D383 that is an `Any`, so a chain through a writer refuses no method.
(7) **A requirement with `returns` is written on one line**, its `;`
too, as a type is (D365); with a signature it is refused in the words
it was. (8) **The refusals' words**: `class C: the method m, its own,
returns Str, and class A's m returns Int: what a class ends with
returns the declared type or one under it (D385)`, the method named by
its kind and where it came from (`its own`, `class P's`, `role R's`),
the declaration by who wrote it, standing at the method when the class
wrote it and at the class's name otherwise; `->side: Shape has no
method side, and this is a Shape by its type (D384); Square has one: a
variable with no type calls whatever its object has`. (9) Programs
that were faults are refusals now where the receiver has a type: an
argument that cannot fit, a result put where it cannot go. One of
25b-ii's fault tests, of `NAME->new(items => [1, 2])`, which is no
fault any more, holds `__CLASS__->new` instead. Rejected: a class
checked against everything above it one by one (the same refusals,
found twice); `$self` typed wherever it is read (a role's method that
hands `$self` to a parameter typed with a class that does the role
would stop compiling, and nobody wrote `$self`'s type).

**D391. What is narrowed: a typed scalar variable every write of which
is in the statements of the function that declares it (step 25d,
Q1).** *(Stevan, 2026-12-04: "(a)", each question put to him in turn,
as the review amended them.)* A `my`, a parameter, a loop's variable,
read in the sub it is declared in, or in the file's own statements for
a file's. A write is every place 25a tests the variable after (D368)
and `undef $v`. A write inside a sub, a closure, a method, a
signature's default, an `ADJUST` or a field's initialiser written
among those statements is not in them (T973): a variable with one is
never narrowed, and its refusal says so. The block of a `map`, a
`grep` or a `sort` runs where it stands and is part of its statement.
So no call can end a narrowing. A variable is its declaration, not
its name. One with no type is never narrowed, and a program with no
annotation compiles as it did. Rejected: a variable a sub writes,
narrowed until any call (a rule that must know everything that calls
back); fields too.

**D392. A field is not narrowed (step 25d, Q2).** *(Stevan,
2026-12-04: "(a)".)* Any method called between a test and a read may
write it. `my $n = $next;` and the test is of `$n`. D387 stands, so
`defined($next) ? $next->total : 0` compiles as it did, undef a fault.
Rejected: narrowed until the next call of anything.

**D393. The tests that narrow, and to what (step 25d, Q3).** *(Stevan,
2026-12-04: "(a)".)* A test narrows a variable only if the whole test
has no write of it (T970), `defined($v = E)` apart. `defined $v`: a
`Maybe[T]` is a `T`. `defined($v = E)` and `defined(my T $v = E)`: the
same, the write being done before the test is made. `$v isa C`, `$v
does R`: the variable is of that, when it is under the variable's own
type, a class below its class, a class that does its role, a role
that does its role; of anything else the test narrows nothing, there
being no type that is two things at once. `$v` alone, of a `Maybe` of
a class, a role, `ArrayRef`, `HashRef` or `CodeRef`: it is defined;
not of a `Maybe` of `Int`, `Num`, `Str` or `Bool`, which may be
defined and false. `!A` changes true for false. `A && B`: true, what
each says when true, `B` read with what `A` says; false, nothing.
`A || B`: false, what each says when false, `B` read with what `A`
says when false; true, nothing. Read from the tree as the parser has
it. Rejected: `defined` alone.

**D394. Where a narrowing holds, and where it ends (step 25d, Q4).**
*(Stevan, 2026-12-04: "(a)".)* **No order inside an expression is
reasoned about** (T970 to T972). The regions, and nothing else is
one. A block: of `if`, `unless`, each `elsif` (its own test true and
every test before it false) and the `else` (every test false), a test
of the chain with a write of the variable narrowing nothing and
ending what the tests before it gave the arms after it; of `while
(T)`, and of `until (T)` for the test false. One statement:
`STATEMENT if T;`, `unless`, `while`, `until`. An expression: an arm
of `?:`, the right side of `&&`, `||`, `and`, `or`. The rest of a
block after a guard, in exactly these shapes: `LEAVE unless T;`,
`LEAVE if T;`, `T or LEAVE;`, `T and LEAVE;`, and `if (T) { ...;
LEAVE; }` with no `elsif` and no `else`, `LEAVE` a `return`, `die`,
`next`, `last` or `exit` with no modifier and, in the last shape, the
block's last statement (T974). Not the block of `do { } while`, which
runs first, nor any part of a `for (;;)`. In a block, statements
before the first that has a write of the variable anywhere in it are
narrowed, and that statement and all after it are not; but a
statement that is exactly `$v = E;` or `$v OP= E;`, no modifier, `E`
with no write of `$v`, reads `E` narrowed. An expression is narrowed
only if it has no write of the variable at all. A write's target has
the declared type wherever it stands. A narrowing does not go into a
sub written in the region. Rejected: no "rest of the block" (the
commonest guard in Perl unserved); a region ended only where a write
is reached, branch by branch (the flow analysis D6 put off).

**D395. `$v //= E;` narrows for the rest of the block when `E`'s type
is under `T`, and no other write narrows (step 25d, Q5).** *(Stevan,
2026-12-04: "(a)".)* A statement with no modifier; `E` a literal, a
typed variable, a call that `returns` it. Not an `Any`, which may be
undef and whose store is tested against `Maybe[T]`, where undef
passes (T975): `$v //= E // 0`. Rejected: any `E`, the store tested
against `T` (`$m //= f();` of an `f` that gives undef runs today and
would fault); every assignment narrowing to what was assigned (a
second mechanism); neither.

**D396. `while (my T $v = <H>)` is the loop it reads as (step 25d,
Q6).** *(Stevan, 2026-12-04: "(a)".)* The variable is a `T` in the
body, tested there each time round, and the store that ends the loop
is not tested, the variable going out of scope with the loop and
nothing able to read it. The same of `while (defined(my T $v =
<H>))`. Only of a `my` in the test of a `while`, and only of a read
of a line: perl adds no `defined` for `shift`. Rejected: no special
form, each such loop saying `Maybe` for a value its body never sees
undef.

**D397. 25d is one part, held by a test at every narrowed read (step
25d, Q7).** *(Stevan, 2026-12-04: "Build it now".)* Under
`CURLY_TYPE_CHECK_ALL` each read the checker narrowed is tested where
it stands against the narrowed type, its failing `internal:`. A
generated table: each test against each region against each of
D368's writes and where it stands, each program refused or run the
same as perl under the knob. No annotated program that compiles
before the step is refused after it, held by compiling every one.

**D398. 25d as built: what D391 to D397 left to the build.** *(The
builder's choices, under Stevan's "Build it now", 2026-12-04; his to
overturn. Each is the simpler of what the decisions allowed.)* (1)
**What the left of `&&` or `||` says of a variable its right side
writes is dropped**, where the whole is a test: found by the review of
the proposal's own programs on the first build, which had kept `defined
$m` through `!defined($m = undef)` because the one write in the test
was a `defined` of an assignment. `defined($v = E)` speaks of `$v`
only when it is the test's one write of it. (2) **A write is found by
reading the tree as it is, every node of it**, a block of `map`, `grep`
or `sort` among them: an assignment, `++` and `--`, a list assignment,
`s///` and `tr`; `undef $v`, `chomp`, `chop` and `substr` of four are
assignments to the parser already. Nothing is listed twice: 25a's
tests and this read are of the same four nodes. (3) **A signature's
default is the sub's own**: a sub's default writing the sub's own
parameter runs before its first statement and ends no narrowing; one
writing a variable of outside it is a sub's write (T973). (4) **`$v
OP= E` reads `$v` narrowed** where it is, so `$n += 1` of a narrowed
`Maybe[Int]` is an `Int` and its store proven. (5) **The typed loop
over input** is `while (my T $v = <H>)` and `while (defined(my T $v =
<H>))` with `T` no `Maybe`, as a statement and not as a modifier; the
line is held to `T` as the body is entered, a fault there naming the
loop's line, and that test is a real one, not a proven one. (6) **The
refusal of a variable a sub writes** is 25a's with `; no test narrows
$m, which a sub, a method or a default writes (D391): take it into a
variable of this block's own`, wherever such a variable is refused as
a `Maybe`, a test in sight or not; a field's has `; no test narrows a
field, which any method may write (D392): take it into a my of this
block and test that`, which the review of the build asked for. (7)
**Narrowing in a closure is not done even of a variable no sub
writes**, D391 having it of the function that declares the variable;
it would be sound, and is left for a program to ask. (8) Under the
knob a narrowed read is tested where one value is wanted of it, which
is where the generator works a variable out by itself; a read that
is an item of a list has no test of its own. (9) **`T or exit;` and `T
and exit;` are not to be written**: D394 has `exit` among what a guard
may leave by, and the parser refuses `or exit`, as it did before the
step and of a program with no annotation, in words about an
assignment that is not there. `exit ... unless T;` is the guard.
Taking `exit` after `or` is a change to the parser, a construct moved
in, and is put to Stevan, not made here. Rejected: a
write found from 25a's own marks, in a first reading of the program
that refuses nothing (two readings of every program, for what the
tree says at once).

**D245. A sub called for nothing: a `sort` it gives back is skipped,
and a range, `(LIST) x N` or `reverse` it gives back is a fault.**
*(The builder's recommendation, under Stevan's standing instruction of
2026-11-27; his to overturn. Found by the differential fuzzer,
`briefs/fuzz/`, T600 and T601.)* perl works a sub's value out in the
context of its call, and for a call that wants nothing (`f();`) that is
no context at all, which several operators read as one value: a range
is the flip-flop (it works out its left end, compares a constant end
with `$.` and warns, and may never work out its right end), `(LIST) x
N` repeats one value, `reverse` joins and reverses a string (and warns
of an undef), and `sort` returns at once, its list worked out and its
block never run. The language worked each out as for a list: a block
that prints, or a range whose left end is a call, printed what perl
does not, and the others were silent where perl warns. **What is done**:
where a call hands its context on in what a sub gives back (behind a
unary plus, to each item of a list, to both branches of `? :`, to the
right of `|| && //`), a sort, with or without a block, is replaced in
a call for nothing by the list it was given, which is what perl does,
and a call there is a call for nothing in turn (an item of a list too:
`return (g(), 1);` calls `g` for nothing, to perl);
and a range, a `(LIST) x N` or a `reverse` there is the fault `f is
called for nothing, and gives back a range, (LIST) x N or reverse,
which perl works out for one value then`, raised as the `return` or
the last statement begins, before any of it is worked out, whichever
branch would have been taken. Rejected: perl's flip-flop, string
`reverse` and scalar repeat for a call for nothing (three operators'
meanings for one rare shape; D2 lets the language fault instead);
refusing the sub (whether a call wants nothing is known only as it
runs: a call through a reference, a `return g()`); faulting every
list-shaped value given to a call for nothing (`return @list;` called
as a statement is common, and perl does nothing with it); faulting on
the sort too (agreeing is the generated list without the sort).

**D246. An index or key of a chain may not change what holds the
container before it.** *(The builder's recommendation, under Stevan's
standing instruction of 2026-11-27; his to overturn. Found by the
differential fuzzer, `briefs/fuzz/`, T602.)* perl works a chain out
left to right: the variable, then each container, then the index or
key after it, holding no count on the container while it does. An
index that assigns the variable the chain starts from (`$v->[f()]`
with `f` storing to `$v`, or `$v->[($v = [7, 8]) ? 0 : 1]`), that
assigns the array or hash whose element it starts from, or that stores
through a reference to what holds a container past the first, can free
the container perl has taken: perl then reads undef from it, with a
warning, or dies (`Modification of a read-only value attempted`, `Not
a HASH reference`), or stores into it and loses the store, where the
language, whose collector keeps what it took, read or stored the old
container, or vivified the new one. Refused, by the checker, for every
chain, read or stored, in `exists` and `delete` and a list assignment
too: the index of hop k may not change the variable or the array or
hash the chain starts from, nor, from an element or past the first
hop, what references reach (D109). Rejected: agreeing with perl (the
container freed, a read undef and a store a death, depends on whether
anything else holds it, which perl counts and the language does not);
faulting as it runs (the language would have to count what holds a
container); refusing only where the container is certainly freed
(when another reference holds it perl agrees with the language, but
whether one does is known only as the program runs). Stricter than
perl where something else holds the container, and where an index
stores through some reference that does not reach it.

**D247. In a branch of `? :` or after a logical operator, a list may
not be repeated by 1, nor by a count perl folds as it compiles.** *(The
builder's recommendation, under Stevan's standing instruction of
2026-11-27; his to overturn. Found by the differential fuzzer,
`briefs/fuzz/`, T603.)* perl 5.42 compiles `(LIST) x 1`, the integer
1 written or folded (`0x1`, `2 - 1`, `!0`, `length("a")`), to the list
alone, and where the repeat is what a `? :` or an `&&`, `||`, `//`,
`and`, `or` may jump to or past, the jump lands on the wrong op:
`my @l = ($v ? (7) x 1 : 0); say scalar(@l), " @l";` prints `70 `, `for my $x ($v ? (7) x 1 : 0)` runs out of memory. A bug of
perl's, like T194's crash; the language printed the sane list. Refused,
by the checker, in those places, through brackets and the items of a
list: the count must be a number written out other than the integer 1
(`1.0`, `"1"` and `2` are fine to perl), or anything with a variable in
it. Rejected: agreeing with perl (garbage); refusing `(LIST) x 1`
everywhere (perl is right outside those places, and model tests write
it); a constant folder to tell which counts perl folds to 1 (the
refusal is cheaper, and a count that folds is rare).

## Step 16d, and what the census's reading asked for

*D250 to D262 are the builder's recommendations (Fable 5.2, 2026-11-27,
in the worktree `step-16d`), taken under Stevan's standing instruction
of that day ("I pre-approve all your recommendations"), each his to
overturn; `PLAN.md`, step 16, "What the census's reading asked for" and
"16d". No second agent could be spawned in that session, so each part's
adversarial review was a separate pass of the builder's, with
generators held to perl (`docs/briefs/step16d-review/`). D259 overturns
a note of D81's and is marked for Stevan to veto.*

**D250. `scalar` without brackets takes an array or a hash, and nothing
binds to it after.** `scalar @a`, `scalar %h`, `scalar keys %h`,
`scalar values %h`, `scalar $r->@*`, `scalar @{ $r }` are what they are
with brackets. perl's `scalar` is a named unary operator over any
expression, reading on through what binds tighter (`scalar @a + 1` is
`scalar(@a + 1)`): every such reading gives the same number, but an
operator that binds tighter after the array is refused all the same, as
after `keys` (T220). Rejected: taking perl's grouping (the same answers,
one more thing to read); `scalar` of a scalar (no meaning but itself).

**D251. `$#a = N;` is a statement that makes the array N + 1 long**,
through a reference too (`$#{ $r } = N;`, `$r->$#* = N;`, making an
undef as `push` does), with `=` alone; N a whole number by an index's
rule, a fault below -1 (T660: perl empties the array in silence); to
every walk a builtin that changes the array, as `splice` is.
Rejected: its value and `+=`/`++` (perl has both; nothing needs them);
perl's silence below -1.
*Amended by the independent review (2026-11-28; the reviewer's default,
Stevan's to overturn): `or die` and its kin (D260) may not follow it.
It had been taken there with a value of its own making, and perl warns
`Found = in conditional` where N is a constant (T676). Rejected: its
value there (perl's is N, and the rule is "a statement alone").*

**D252. `undef EXPR;` is a statement, read as the assignment it is**:
`$x = undef;`, or `@a = ();` and `%h = ();` for a whole container,
through references too, so that every rule of an assignment holds.
Refused: a slice (T661: perl makes only its last element undef), and
`undef` with a target where a value is wanted. Rejected: a value (perl
gives undef; one more meaning for one word).

**D253. `do BLOCK while TEST;` and `until` are in: the block, then the
test; no loop to perl, so no `last` or `next` with no label in it, and
no label on it.** Amends D58, which left it out for want of `do BLOCK`:
the form has no value, so D18 has nothing to say of it. A `my` in its
test, and a `die` there (T663: perl 5.42 runs `do { } while (die ...)`
for ever), are refused. Rejected: D58's "for now"; a loop form whose
`last` leaves it (perl's leaves the loop round it, T64).

**D254. `substr` of four arguments is a statement on a scalar variable;
lvalue `substr` is cut.** The piece is three arguments' piece exactly,
outside the string a fault; the variable is assigned the new string.
Refused: its value (perl's is the piece taken out), any first argument
but a scalar variable. Cut: `substr(...) = ...` and `\substr(...)`
(D17: places do not flow), which the four-argument form says.

**D255. POD, `__END__`, `__DATA__`, `__FILE__` and `__LINE__` are in.**
POD where a statement may begin, from a line `=` and a letter to a line
`=cut` and no more of a word (T666: `=cut` alone begins it), refused
elsewhere, and a `# line N` in it refused as D147 refuses one outside
(T667: perl honours it there). `__END__` and `__DATA__` end the program
where a statement may begin (`<DATA>` stays out, D20). `__LINE__` is
the token's own line (T665), `__FILE__` the path compiled, refused if it
is not printable ASCII. Rejected: POD anywhere a line begins (perl
refuses it mid-statement).
*Amended by the independent review (2026-11-28; the reviewer's default):
"where a statement may begin" is not after the closing brace of a block
that stands in an expression (`do { }`, `map { }`, `grep { }`, `sort
{ }`), nor after a `;` between a `for`'s brackets (T674), and POD begins
with `=` and a letter of ASCII, not `_` (T673): perl compiles none of
those, and the compiler took them all for POD.*

**D256. The case escapes `\U \L \Q \E \u \l` are in, a plain subset of
perl's rules, and `quotemeta` with them.** `\U`, `\L`, `\Q` begin a run
to `\E` or the string's end, none inside another; `\u` and `\l` cover
the rest of the string, as perl's do, and may stand first in a run.
Refused: a run in a run (perl's replace one another or nest), `\u` or
`\l` after a run's start, `\E` with nothing open (perl warns), `\F`.
Rejected: perl's whole rules (a stack with replacement and swaps, met
by nobody); `\F` as `lc` (wrong for `ß`).
*Amended by the independent review (2026-11-28; the reviewer's default):
a `\u` or `\l` first in a run is in the run and ends with it, as perl
has it, but for `\L\u` and `\U\l`, the two perl swaps, which go on past
the run's `\E` as D256 said of them all (T677: `"\U\u$e\Eabc"` with
`$e` empty is `abc`, and the compiler printed `Abc`). Refused: `\E`
hard after a `\u` or `\l` in a run (`"\U\u\Eabc"` is `ABC` to perl, an
answer of its own), and a second `\u` or `\l` first in a run. Rejected:
refusing every `\u` or `\l` in a run (`"\L\u$name\E"` is the idiom).*

**D257. `uc`, `lc`, `ucfirst`, `lcfirst` and `quotemeta` past ASCII are
perl's own tables**, generated from perl 5.42 by
`briefs/step16d-cases.py` into `runtime/cases16d.c`, a string mapped a
character at a time, which perl was asked too; but `uc` of two U+0345
together is a fault (T664: perl makes one U+0399). Rejected: Unicode's
tables from another source (another version, another answer somewhere);
keeping the fault (the commonest thing a program in another language
asks of a string).
*Amended by the independent review (2026-11-28; the reviewer's default):
the fault is for a U+0345 before any combining mark, not only before
another U+0345 (T675: perl's `uc` moves the U+0399 it makes past every
mark that follows, `uc "\x{345}\x{301}"` being U+0301 U+0399, and the
compiler printed them the other way round). The marks are perl's own
(2,501 characters, its `\p{M}`), asked of perl 5.42 by the tables'
generator and kept in `runtime/cases16d.c`. Rejected: perl's rule
ported, which the table now allows (the agreement with perl the working
rules prefer; D257 had chosen the fault for the one case it knew, and
this keeps its choice: Stevan's to turn round).*

**D258. `scalar reverse LIST` is in; `reverse` where one value is
wanted by context alone stays refused.** The list joined, its
characters reversed; a list with nothing in it a fault (T672: perl
reverses `$_`). Rejected: reverse by context (T23: the same word, two
functions, chosen by where it stands).

**D259. A loop over one range freezes nothing its ends name, D77 does
not guard it, and a sub with no name may take its variable** (T668,
T669, T172). *Overturns D81's note that `for my $i (0 .. $#a)` freezes
`@a`, and its "rejected for now: an exception for a range's ends",
and widens D166; Stevan's to veto.* perl works a range's ends out once,
before the loop, and the generated code counts between two C integers
it worked out then: no store in the block can be seen by the loop. The
freeze stays for every other list: a range with other items, under
`reverse`, the lists of `map`, `grep` and `sort`, and an array walked
itself. The loop's variable stays read-only. Rejected: leaving the
commonest loop in Perl a fault (85 of the census's 178 LOUD probes, and
an insertion sort of the examples); the exception for `map`, `grep` and
`sort` (their lists are built and frozen whole; nothing asked for it).

**D260. `EXPR or die LIST;` and `EXPR or return ...;`, `or last`, `or
next`, and `and` likewise, are statements: `STATEMENT unless EXPR;` (or
`if`), written the other way round.** Amends D56 and D146. Only those
four after the word, nothing after them; a `my` on the left is declared
for what follows, unseen by the statement after the word, as in perl;
`Found = in conditional` is D53's refusal already. Refused: a list
assignment on the left (T670: perl tests its count), a modifier after.
Rejected: any statement after the word (`$x = 1 and $y = 2;` is two
statements, D56); D146's "step 21 may want it" (the idiom is in every
program, files or not).

**D261. A message "written to end in a newline" (D150) is also a
concatenation whose last piece is one, and a `sprintf` whose literal
format ends in a newline.** perl adds no line to either. Not a `join`
(its last item decides, unseen), not a format whose newline is not its
last character, not `x`. Amends D150.

**D262. `sort(LIST)` and `sort({ ... } LIST)` with the bracket hard
against the word are in; every refusal of a bare `sort` holds inside
the brackets.** Amends D89. perl is silent for it, and reads the
brackets as the bare form's list (T671: a word first is still a sub to
compare by). Refused: a blank before the bracket (perl warns, T190), a
subscript after it. `map(...)` and `grep(...)` stay refused (D85).
Rejected: brackets for `map` and `grep` too (their expression form is
the one D85 cut).

## Step 22: numbers and time

**D200 to D207. Step 22, numbers and time: each question answered with
its recommendation.** *(User, 2026-11-27: "I pre-approve all your
recommendations, so do not ask me for confirmation and just keep
building." The recommendations are Fable 5.2's, 2026-11-27, made in a
worktree of their own beside step 17a; each is his to overturn.
`PLAN.md`, step 22, has the text and what was rejected; `TRAPS.md`,
T470 to T488, the programs; `briefs/claims22.py` holds each to perl.)*
**D200. Three sub-steps, and a fourth left** (built 2026-12-04: D407
to D412)**.** 22a the numeric
builtins (`int`, `abs`, `sqrt`, `sin`, `cos`, `exp`, `log`, `atan2`,
`hex`, `oct`), 22b the bit operators (`& | ^ ~ << >>` and `&= |= ^=
<<= >>=`), 22c `rand`, `srand` and `time`. Left as 22d: `localtime`,
`gmtime` (a list and a string of the date, and for `localtime` the
machine's time zone, which the oracle and the program would have to
share), `sleep` (which would have to move the virtual clock), `times`,
`use integer` (another meaning for every arithmetic operator), and
`ceil` and `floor` from `builtin`. Rejected: the dates now.
**D201. `int` and `abs` give an Int where perl gives an integer, a Num
where it gives a float, and a fault where perl's integer is unsigned.**
`int`: an Int is itself; a Num strictly between -2^63 and 2^63 the Int
it cuts to; from 2^63 below 2^64 a fault; otherwise the Num (perl's own
test, `value > IV_MIN - 0.5`, keeps -2^63 a float, T470). `abs`: an
Int's magnitude, a fault for -2^63; an integral Num's (whole, below
2^53) the Int; any other Num, and any string with a point and no
exponent (T487), the Num. Rejected: a Num always (`int(1e17)` would
print `1e+17`: WRONG); an Int always (WRONG at -2^63 and past 2^64).
**D202. `sqrt`, `sin`, `cos`, `exp`, `log` and `atan2` give a Num, the
C library's, as perl's is.** `sqrt` of a number below zero and `log`
of zero or below are faults (perl dies, T481); an infinity is D37's;
a result that underflowed or set `errno` is noted for D151 (T472),
each underflow whether or not the library said so. **A negative zero
given to `atan2`, either side, is a fault** (T79, T484), and so is a
string that is a zero with a minus given to any of the six (perl reads
it as -0 or 0 by its past, T484). Rejected: agreeing with perl's fresh
`"-0"`; faulting every Num negative zero in all six (no safer: its sign
shows only in `atan2` and `sprintf`, which fault).
**D203. `hex` and `oct` take exactly what perl takes in silence, and
nothing more.** The argument made a string as `.` makes one; `hex`, an
optional `0x`, `0X`, `x` or `X`, then hex digits with one `_` before
the first or between two; `oct`, blanks first, then `0x`/`x` with hex
digits, `0b`/`b` with binary ones, `0o`/`o` or nothing with octal
ones; no digits at all is 0. What perl warns of, what it stops at in
silence (`oct("755 ")` is 493, `oct("7z")` 7, `oct("-10")` 0), and an
answer past 0xFFFFFFFF (`non-portable`, as D38 for a literal) are
faults. Held to perl over 204,205 strings (`briefs/step22-hexoct.py`).
Rejected: perl's silent stops (a rule that is perl's toke.c again, for
programs that rarely mean it).
**D204. The bit operators are numeric, on 64 bits, and perl's unsigned
answer is a fault from 2^63.** Each operand a whole number by
`substr`'s rule (cut toward zero, an Int, T103's fault: T475 shows
perl's two answers), taken as its 64 bits; `~5`, `-1 | 0`, `1 << 63`
fault, as perl prints an unsigned integer the language does not have
(T474). A shift count by the same rule; negative shifts the other way,
64 or more gives 0 (T476). An undef on the left of `|=` and `^=` is 0,
as perl has it in silence; elsewhere D48's fault (T477). `&.`, `|.`,
`^.`, `~.` and their assigning forms, perl's string bitwise operators,
are cut (T46), and refused by name. Rejected: signed answers modulo 2^64
(`~5` as `-6`: WRONG); `use integer`; a fault for a fractional operand
(perl cuts it with one answer).
**D205. `rand` and `srand` are perl's drand48, ported.** `rand(N)` is
N times the next value, N by D40, 0 or none meaning 1; a `rand` before
any `srand` seeds itself. `srand(N)` takes an Int of 0 or more, a whole
Num from 0 below 10^15, or a string of digits alone, and seeds with its
low 32 bits; its value is N, or the string `0 but true` for 0;
`srand()` seeds with a seed of the runtime's choice (D14), its value.
Anything else in `srand` is a fault, since perl reads the argument as a
string (`srand(-1)` is `srand(1)`, T479). Rejected: the C library's
`drand48` (the same numbers, but not perl's by construction); perl's
reading of the string (`grok_number` again, for nothing a program
means).
**D206. `time` is the C library's clock, or a virtual one: the knob
`CURLY_TIME`.** A whole number of seconds, read as the collector's
knobs are (D63), 0 or unset for the machine's clock; set, `time` is it,
always. `t/knobs.sh` sets it to 1800000000 for every test, so real time
is never used in one. Rejected: a clock that moves at each read (`time
- time` would not be 0, which it is to perl in any test); no knob.
**D207. The grammar.** The nine are named unary operators (D41);
`atan2` a function in brackets; `rand` and `srand` named unary
operators whose argument may be left out where an expression ends or
before an operator that cannot begin a value (T488), refused before
any other (T485); `time` a term, after which an operator comes, and
`time()` with nothing in the brackets; `rand(...)` and `srand(...)`
may stand alone as statements, `time;` and `int(3);` may not (T483).
D53's folding covers the new builtins and operators but not `rand`,
`srand`, `time` (T482). The file-handle guess (T111) takes `~` and
`<<` hard against anything but a blank or `=` after `say $x` (T478).
Rejected: `rand` only in brackets (`int rand 6` and `rand @a` are what
Perl programmers write); `atan2` without brackets.
**D208. What the review of step 22 found, answered.** *(The builder's
recommendations, Fable 5.2, 2026-11-27, under the same standing
instruction; `briefs/step22-review/FINDINGS.md`, by a reader who did
not write the proposal, a separate Claude Code process given it and
perl.)* (1) A numeric comparison (`== != < > <= >= <=>`) without
brackets as either operand of `&`, `|` or `^` is refused (T489): perl
warns of a precedence problem unless it has folded the comparison
away, and the refusal takes the constants too (T486), one rule being
simpler than perl's fold; the assigning forms do not warn, and stay
in. (2) `abs` of a string with a point is the Num (T487, found
building it too): so `atan2(0, -abs("0.0"))` faults where perl prints
pi, and a whole one from 10^15 faults at D36. (3) The evidence for
D203 is `briefs/step22-hexoct.py`; "blanks" are D40's six, and a
trailing `_` is a fault in every base. (4) `srand`'s value is the Int
its argument is (`srand("042")` gives 42). (5) `~` of any number not
below zero faults, and so does the idiom `$flags & ~$mask`: recorded
in `DIFFERENCES.md`, not taken in (an and-not would be a second
operator for one spelling). (6) `&.5`, `~.5` are perl's string
operators by the longest token, refused by name. (7) errno is cleared
before each call and read after it, and every subnormal or vanished
answer is noted whatever errno says, for macOS's library, which sets
none. (8) A shift by -2^63 has its test. (9) `atan2(` joins `substr(`
and `index(` in the file-handle guess, as a function of the table.
Rejected: perl's fold, modelled, for (1).

**D407 to D412. Step 22d, dates, `sleep`, `floor` and `ceil`: each
question answered with its recommendation.** *(User, 2026-11-27: "I
pre-approve all your recommendations, so do not ask me for confirmation
and just keep building." The recommendations are Fable 5.2's,
2026-12-04, asked for by Stevan's "Lets finish off step 21 and 22";
each is his to overturn. `PLAN.md`, step 22, has the proposal;
`TRAPS.md`, T981, T985, T988, T989 and T992, the programs;
`briefs/step21c-22d-review/`, the review.)*
**D407. `gmtime`.** Where a list is wanted, perl's nine numbers
(seconds, minutes, hours, day of the month, month from 0, year less
1900, day of the week, day of the year, 0), each an Int; where one
value is, its string (`Thu Jan  1 00:00:00 1970`). A named unary
operator; with no argument, of `time`, and only where the expression
ends (`gmtime + 1` is `gmtime(+1)` to perl: refused, T992). A Num is
cut down to the whole number below it, as perl cuts it (T981:
`gmtime(-1.9)` is two seconds before 1970, where `int` would say one).
**From the year 0 through the year 9999** in UTC, a fault outside
(T985: perl goes on to years of many digits, and at the far ends gives
undef and two warnings). A sub that gives one back gives a list (D18).
Rejected: perl's whole range, for a year no program prints and a
string with no fixed width.
**D408. `localtime`** is the same in the machine's zone, by the C
library's `tzset` and `localtime_r`, as perl's is for an argument in
those bounds; the bound is the argument's, so a zone west of Greenwich
prints the year -1 at the first second, as perl does. Its ninth number
is whether summer time holds. `%ENV` cannot be written (D216), so no
program moves its zone. **What the C library leaves in errno the first
time is kept, as perl keeps it** (T988: glibc looks for a file named
for a POSIX rule, finds none, and an uncaught `die` then exits 2), and
`$!` may be read after it as after a call that failed. The tests' zone
is `TZ=UTC`, a line of `t/knobs.sh`; a test of another says so in `#
env:` with a POSIX rule, which needs no file of zones. Rejected: a
zone table of the runtime's own.
**D409. `sleep`.** `sleep(N)` or `sleep N`, a named unary operator that
may be a statement alone; gives the whole seconds, an Int. Under the
virtual clock (D206) it waits for nothing and moves the clock on, so
`time` after it says what perl's says; without, it sleeps. A Num is cut
to its whole seconds. Below zero is a fault (perl warns and gives 0),
and so is 2^31 or more (perl sleeps the low 32 bits). `sleep` alone,
forever to perl, is refused.
**D410. `floor` and `ceil`**, which `use v5.42` brings from `builtin`:
named unary operators with an argument always. The C library's, of the
argument as a double: an Int beyond 2^53 loses its last digits, as in
perl. **A whole result below 10^15 in size is an Int**; a zero with a
minus stays the Num it is; from 10^15 on the result is the Num, which
perl prints as `1e+15` (T989) and which the runtime faults for when
printed, as it does for any whole Num of that size. perl's are floats
always; below 10^15 nothing perl prints or computes tells one from the
integer (the review ran `+ - * / % ** x << | ~ ++ sprintf` on both),
and an Int is what an index, a shift and a typed place want. The
proposal's first rule was "below 2^53, as `abs`'s" and was WRONG.
Rejected: a Num always, which every `$a[floor($n / 2)]` would have to
pass through `int`.
**D411. `times` is cut**: four numbers of the machine's that no two
runs agree on and the virtual clock does not own. Refused by name.
**D412. `use integer` is cut**, and D16's "until a step proposes it"
ends for it: a second meaning for every arithmetic operator, chosen by
a line far from the operator. D200's 22d is built with this entry;
`trim` and `indexed` stay Later, the prelude's.

## Step 21: files and the outside

**D210 to D221. Step 21a, the outside but files: each question
answered with its recommendation.** *(User, 2026-11-27: "I pre-approve
all your recommendations, so do not ask me for confirmation and just
keep building." The recommendations are Fable 5.2's, 2026-11-27; each
is his to overturn. `PLAN.md`, step 21, has the text and what was
rejected; `TRAPS.md`, T500 to T515, the programs; `briefs/claims21.py`,
the claims.)*
**D210. Step 21 is three sub-steps**: 21a stdin, `@ARGV`, `%ENV`,
`exit`, STDOUT, `printf` to a handle and one environment for the
checks; 21b `open`, `close`, handles as values, `<$fh>`, `print
{$fh}`, `$!`, a clean directory per run; 21c file tests and
directories. Each is proposed in full, reviewed and built before the
next. Rejected: one step.
**D211. `<STDIN>` is the one readline of 21a**: a line, or undef at
the end, where one value is wanted, and every line that is left where
a list is, wherever an array is its count or its elements; each byte a
character without `use open`, UTF-8 with it, and every sequence perl's
`:encoding(UTF-8)` warns of a fault, `malformed UTF-8 read`, a
character cut short at the end too, which perl drops in silence
(T502). `readline`, `<>`, `<<>>`, `<FH>`, `<$fh>` and globs are
refused. Rejected: `readline(STDIN)` beside it; decoding without `use
open`.
**D212. `while (... = <STDIN>) { }` is tested with `defined`, as perl
tests it; a readline, or `=` of one, as the whole test of `until`, a
C-style `for` or a loop modifier is refused, and `while (<STDIN>)`
(perl's global `$_`)** (T501, T511). Elsewhere a line is tested for
truth. Rejected: following perl into the other shapes.
**D213. An element assigned a readline is refused when working out
which element could read a line or call a sub**: perl reads the line
into the element after working it out, against D80 (T508-order).
Rejected: generating that assignment in perl's order; refusing every
element there.
**D214. `eof(STDIN)`, brackets always**; `eof()` and `eof` alone are
refused (T509).
**D215. `@ARGV` is an ordinary array, filled as the program starts**,
each argument a string of its bytes; `my @ARGV` is refused (T503,
T505).
**D216. `%ENV` is a hash filled as the program starts, and read-only**:
a store, a `delete`, an assignment, through a reference too, is the
fault `%ENV is read-only`; `my %ENV` is refused (T504, T505). Its keys
are in the environment's order (D27). Rejected: a writable `%ENV`
that makes strings of what is stored, as perl's does.
**D217. `exit` is a statement**: `exit;`, `exit EXPR;`, `exit(EXPR);`,
with an `if` or `unless`; its argument a named unary operator's, an
operator after it refused; the status the low eight bits of a whole
number; stdout and stderr flushed; no `try` catches it (T506, T507).
Rejected: a fault outside 0 to 255.
**D218. STDOUT is a handle beside STDERR after `say`, `print` and
`printf`, and `printf` to either formats** (T500: the compiler took
`printf STDERR` since the merge of 15b and 16b, and printed the
format as text). A handle in brackets, `printf(STDOUT ...)`, is
refused.
**D219. `chomp(my $x = EXPR);` and `chomp($x = EXPR);`**: the variable
is assigned what `chomp` makes of the value (T512).
**D220. One environment for perl and the program in every check**:
`PATH`, the collector's knobs and the test's `# env:` (perl has its
seed beside them, T514); `t/oracle/Warned.pm` marks `exit`, so a
`dies` test that ends by `exit 255` fails; a claim may give perl
stdin, arguments and an environment. Closes the step-21 items of
`TRAPS.md`, "The checks themselves", but the clean directory per run,
which is 21b's. Rejected: the machine's whole environment for the
program.
**D221. `finally` and `defer` stay refused** (D144 stands): nothing in
21a needs cleanup, and 21b's handles are closed when collected or at
the end. Rejected: taking them now (perl warns of `finally`; `defer`
needs `use feature`, which D16 cuts).

**D222 and D223. The adversarial review of step 21a: the reviewer's
defaults.** *(Fable 5.2, 2026-11-28, a reader who did not build 21a,
under the user's standing instruction of 2026-11-27; each is his to
overturn. `briefs/step21-review/README.md` has the findings, `TRAPS.md`
T517 to T522 the programs.)*
**D222. A line assigned is tested for truth only where perl says
nothing, and a line read stands beside no constant test.** Two
refusals. (1) `TARGET = <STDIN>` as the left operand of `&&`, `||`,
`and` or `or`, or as the whole test of an `if` or `unless` that has no
`else` and no `elsif`, block or modifier: perl warns `Value of <HANDLE>
construct can be "0"; test with defined()` (T518). It stays in as the
test of an `if` with an `else`, of an `elsif`, of `? :`, under `!`, and
on the right of `&&` and `||`, where perl is silent; D212's `while` is
untouched. `//` is refused with `&&` and `||`, where perl is silent:
no pass tells the three apart, and nobody is known to write it.
(2) `<STDIN>`, or `=` of one, as the operand that is left when perl
folds a constant test away, `1 && ...`, `0 || ...`, `1 ? ... : ...`:
perl then reads it as if it stood alone, the element before the line
(T519, against D213's check) and a loop's test with `defined` (T520,
against D212's). "Constant" is D53's `folds`, which says yes to a
little more than perl folds. Rejected: following perl's folding and
giving its answers (a folder of the compiler's own, to be held to
perl's, for programs nobody writes); a fault as the program runs for
(1) (the shapes are known as it compiles). T521 and T522 change no
rule: the first agrees with perl, the second is D130 kept.
**D223. `PATH` is `/usr/bin:/bin` for perl and the program in every
check**, not the machine's (D220 gave both the machine's): a test that
prints `$ENV{PATH}` passed on the machine that wrote its `.expected`
and would fail on the next. Neither perl nor the program is found by
it. Rejected: no `PATH` at all (a program that asks whether it is set
is a fair test).

**D270 to D283. Step 21b, files and handles: each question answered
with its recommendation.** *(Fable 5.2, 2026-11-28, under the user's
standing instruction of 2026-11-27, "I pre-approve all your
recommendations"; each is his to overturn. `PLAN.md`, step 21, "21b,
the proposal", has the text and what was rejected; `TRAPS.md`, T680 to
T699, the programs; `briefs/claims21.py`, `STEP21B`, the claims.)*
**D270. 21b is text files through lexical handles**: `open` with three
arguments, `close`, `<$fh>`, `eof($fh)`, `print`, `say` and `printf` to
a handle, and `$!`. Refused for good or until asked for: `open` with
two arguments, a mode with a layer or a `+`, a mode that is not a
literal, pipes, `binmode`, `seek`, `tell`, `readline`, `local $/`,
`$.`. 21c keeps file tests, `unlink`, `rename` and directories.
Rejected: all of it in one step.
**D271. A file handle is a reference**, of a fifth kind beside an
array's, a hash's, a scalar's and a sub's: true, defined, `==` and `!=`
by identity, D112's fault wherever a number or a string is wanted
(perl writes `GLOB(0x...)`), `ref` gives `GLOB`, a `die` throws one as
itself. `open`'s first argument is `my $x` or a scalar variable: undef
there is given a new handle, a handle is opened again in place, as
perl opens the same glob again (T685), anything else is the fault `not
a file handle`. A failed `open` leaves a handle too (T686). Rejected: a
kind apart with faults of its own (every operator would name it);
refusing `open` of a variable that holds a handle (perl's answer is one
line of the runtime).
**D272. The language keeps perl's errno.** Three things change it: an
`open` that works sets it to what asking whether the file is a
terminal leaves (ENOTTY, 25: the runtime asks too, with `isatty`); an
`open` that fails sets it to the system's reason; a readline that
meets the end of its input, a file's or stdin's, for the first time
sets it to 0 (`eof()` does not, and the end once met is not looked for
again). An uncaught `die` exits with it when it is not 0, as perl does
(T680, T681). D151 stands beside it: after a number underflowed an
uncaught `die` is still a fault. The claim this rests on, that nothing
else in the language moves perl's errno, is held by
`briefs/step21b-review/errno.py` over every golden test perl runs to
its end, and every step that adds something that could (step 22's
`sqrt`, `log`, `exp`; 21c's file tests) must rerun it. Rejected: a
fault for every uncaught `die` after an `open` (D151's way: it takes
away the message of `open(...) or die "...: $!"`).
**D273. `$!` is a string, and is read only while the last `open`
failed**: the system's words for the reason, as perl gives them
(`strerror`). Read when no `open` has been tried, or when the last one
worked, or after a read met the end of its input, it is the fault `$!
where no open has just failed` (perl gives the empty string, or
`Inappropriate ioctl for device`, by its past). Where a number is
wanted it is a string that is no number, D40's fault (perl gives the
number of the error, which differs between systems). In double quotes
`$!` is a piece; before `[`, `{` or an arrow and one of them it is
refused (perl reads `@!` or `%!`, T689). Refused: `$! = ...`, `${!}`,
`%!`, `@!`. Rejected: only in the `die` of `open(...) or die`; perl's
text whatever the past.
**D274. `open(...) or die LIST;` and `open(...) || die LIST;` are
statements, and so after `close(...)`**: the one place a statement is
joined to another (against D56, D146), because it is how Perl opens a
file. `open` is a value like any builtin's, `1` or undef, and stands
where one may (`die ... unless open(...)`, the test of an `if`); as a
statement alone it is done for what it does. A `my` in its first
argument is the statement's own, or an `if`'s, `unless`'s or `while`'s
test's. Rejected: `open(...) or return`, `or warn`, `or next` (an `if`
says them).
**D275. Only plain files.** `open` of a directory (which perl opens,
and then reads nothing from, T688), a device or a pipe is the fault
`open of what is not a plain file`; a NUL in a name (perl warns) and a
character past ASCII in one (perl's bytes for it depend on the
string's past) are faults; undef for a name is D48's (perl opens a
file with no name). Rejected: `/dev/null` and the like (a program that
wants no output prints none).
**D276. No file is open twice when one of the two is for writing**:
the `open` that would make it so is the fault `open of a file the
program has open, one of the two for writing`, by the file itself (its
device and number), after a collection has closed every handle nothing
holds. perl holds back what is written (8192 bytes) and frees a handle
the moment its last reference goes (T692); with this rule nothing a
program reads can tell when a write reached its file, so the runtime
buffers as it likes and a handle dropped without `close` is closed
when it is collected, or as the program ends, whichever way it ends.
Rejected: perl's buffer and its moment of freeing, copied (the second
needs a count of references).
**D277. What perl warns of, or answers in silence, for a handle used
the wrong way is a fault**: a read or `eof` of one that is not open or
is open for writing, a write to one that is not open or is open for
reading (perl warns of all but `eof` of a closed one, which is true in
silence); `close` of one that is not open (perl: false, errno 9, in
silence); a write the system refuses. Rejected: perl's silent answers
(each is a mistake in the program, and the second needs errno 9).
**D278. `print $fh LIST`, and `print { EXPR } LIST`**, and so `say`
and `printf`. A scalar variable first after the word is a handle when
a blank follows it and then what begins a value: a quote, a digit, `$`
or `@`, a word that is no operator, `!` not before `=` or `~`, a
heredoc, `(`; the last is then refused as it is after `STDERR` (the
list has no brackets of its own), and so is `\` (perl warns). T111's
refusals stand (`print $fh -1`). In the braces one expression. The
handle is worked out, and looked at, before the list (T683). Rejected: the braces only (D21's
wariness: the plain form is what is written).
**D279. A `die` or a `warn` whose message does not end in a newline,
while the handle read last is a file's, still open, that has given a
line, is a fault.** perl adds `, <$fh> line N` to the message while
that handle lives (T682), and when a handle dies is perl's count of
references. Exact where it can be: stdin's is named as before (T516);
a handle that was closed is not named; `eof($fh)` makes `$fh` the
handle read last, as in perl. Rejected: always naming an open handle
(WRONG once perl has freed it); refusing every such `die` in a program
that reads a file.
**D280. A file's bytes and characters are stdin's and stdout's**
(D39, D211): without `use open ':std', ':encoding(UTF-8)'` each byte
read is a character and a character past ASCII written is a fault;
with it both ways are UTF-8 and every malformation is a fault.
Rejected: `'<:encoding(UTF-8)'` in the mode (one way to say it).
**D281. `<$fh>` is `<STDIN>` with another handle**: one scalar
variable in the angle brackets, and D211 to D213 and D222 hold of it
word for word, a list where a list is wanted too. `eof($fh)` has
brackets, as `eof(STDIN)` has. Rejected: `<$h{fh}>` (a glob to perl),
`readline($fh)` (a second spelling).
**D282. Every run of a test is in a directory of its own**, perl's
and the program's: empty but for the files the test's `# file:
NAME=BYTES` headers name (as `# stdin:` writes bytes), made before the
run and removed after it, the test's own source at the path it has in
the repository so that every message names it as before. And with at
most 256 files open at once, whatever the machine allows. Rejected: a
directory a test names (two runs of perl, eight seeds each, would
share it).
**D283. `close $fh;` without brackets is in, as a statement on one
scalar variable**, with `or die` or a modifier after it; `close(EXPR)`
takes one value. Rejected: `close` with no argument (the handle
selected last, to perl).

**D284 to D286. The review of step 21b: the builder's defaults.** *(Fable
5.2, 2026-11-28, under the user's standing instruction of 2026-11-27;
each is his to overturn. `PLAN.md`, step 21, "What the review found
(21b)"; `TRAPS.md`, T694 to T696.)*
**D284. `$!` stands in a string, or alone on the right of `=` to a
scalar variable, and nowhere else.** `$!` is perl's own variable, and
perl reads a variable when the operator it is an operand of runs (D14):
`say $!, f();` and `$! . f()` say what `f` left there, `$h{f()} = $!`
too, and a sum that underflows between changes it as well (T695). A
value of the language is made where it stands; so `$!` is refused
wherever the two could differ, which is everywhere but a string
(`"$!"`, made where it stands, T196) and `my $why = $!;`. D273's rule
for when it may be read stands. Rejected: a slot of its own that the
runtime keeps, read late as a variable is (every operator would have to
know the value that says "no open has just failed"); refusing only
when something after it in the statement could move errno (which
something is, is a list as long as the language).
**D285. `open`'s third argument is one value by how it is written.**
To perl it is a list (T694): an array there is its elements, each an
argument, and a line read reads every line. So an array, a hash, a
list, a slice, a range, a line read, `map`, `grep`, `sort`, `reverse`,
`keys`, `values`, and a `? :` or `||` with such an arm, are refused
there; a call that gives a list is D18's fault as the program runs.
Rejected: perl's list (one name is the file's, two are a death: nothing
is gained by an array of one).
**D286. T111's refusal holds after `die`, `warn`, `join`, `reverse`
and `sprintf` too.** perl guesses that a scalar variable first after a
list operator is a file handle when a blank and then what could begin a
value follow it, after every list operator (T696): `warn $x -1;` and
`join $x -1, ...` do not compile. Steps 10a, 15 and 16b took them, and
ran them as a subtraction. Refused, with T111's message, brackets
between or not. Rejected: nothing; they are no Perl.

**D287. The independent review of step 21b: perl has a handle in its
hand before the rest of its statement is worked out, and counts no
reference for it.** *(Fable 5.2, 2026-11-28, a reader who did not build
21b, under the user's standing instruction of 2026-11-27; his to
overturn. `briefs/step21b-review/INDEPENDENT.md`; `TRAPS.md`, T697 to
T699.)* Two statements take a handle first and work something out
after: `print`, `say` and `printf` to a handle, whose list comes after
(T683), and `open`, whose name does. perl's stack counts no references,
so what is worked out after may free the handle perl is holding: a
print's list that assigns the handle's variable, deletes its key or
drops the reference it was reached through leaves `print() on unopened
filehandle` and an empty file (T697); an `open` whose name assigns its
variable dies, or opens another variable's handle (T698). And `open`
has made its handle, or looked at what its variable holds, before the
name is worked out: the name sees a handle there (T699). So:
(1) **`open` makes or takes its handle first, then works its name
out**, as perl does; what the variable holds that is no handle is the
fault it was, before the name. (2) **`open`'s name may not change the
variable the file is opened in**, by an assignment, through a sub it
calls or through a reference: refused, for `open(my $fh, ...)` too,
whose `my` a sub written below it can assign. (3) **No item of the list
of a `print`, `say` or `printf` to a handle may change what gives the
handle**: the variable, the array or hash of an element, the head of a
chain and what references reach, as D76 names them; refused. A handle
that a call gives (`print { out() } ...`) is held by the call's value,
and is in. Rejected: counting, for these two statements only, whether
another reference to the handle lives (a collector does not know, D276
and D279 are the same wall); a fault as the program runs when the
variable no longer holds the handle that was taken (it catches the
assignment, and not a key deleted or a reference dropped while a copy
is held elsewhere, where perl is right and the fault would be noise);
letting a list that only opens the handle again through (perl writes to
the new file, and so would the language: it is refused because an
`open` is an assignment to its variable for every walk there is, and no
program was found that wants it).

**D399 to D406. Step 21c, file tests, `unlink`, `rename`, `mkdir`,
`rmdir` and directories: each question answered with its
recommendation.** *(User, 2026-11-27: "I pre-approve all your
recommendations, so do not ask me for confirmation and just keep
building." The recommendations are Fable 5.2's, 2026-12-04, asked for by
Stevan's "Lets finish off step 21 and 22"; each is his to overturn.
`PLAN.md`, step 21, has the proposal; `TRAPS.md`, T976 to T992, the
programs with perl's output; `briefs/step21c-22d-review/`, the review of
the proposal by a reader who did not write it, which found six WRONG
and seven places an implementer could go wrong.)*
**D399. What 21c is.** In: the file tests `-e -f -d -s -z -r -w -x`;
`unlink`, `rename`, `mkdir`, `rmdir`; `opendir`, `readdir`, `closedir`.
Refused by name, until a program asks: every other file test (`-l -p -S
-b -c -t -o -O -R -W -X -u -g -k -T -B -M -A -C`), `stat` and `lstat`,
`chmod`, `chown`, `utime`, `chdir`, `link`, `symlink`, `readlink`,
`glob`, `rewinddir`, `telldir`, `seekdir`. Rejected: `stat`, a list of
thirteen of the machine's numbers no test can hold to anything; `-M -A
-C`, days since the program began, which the virtual clock (D206) and
the file system's clock do not share; `chdir`, a process's state every
name after it is read against, which D282's directory per run would
have to follow; `glob`, a pattern language of its own.
**D400. A file test is one word, a named unary operator (D41).** A
minus hard against one of the eight letters, with no letter, digit or
underscore after and no `=>`, wherever a value may begin. Its operand
is everything that binds tighter than a comparison (`-e "a" . "b"` is
of `ab`; `-s $f > 100` compares the size). **Brackets do not end its
operand, to perl** (T976: `-s($n) + 1` asks the size of the file `1`),
so brackets right after a file test with anything after them that would
join the operand (`+ - * / % x . ** << >> =~ !~ [ ->`) are refused:
write `(-s $n) + 1`. Refused besides: a list in the brackets (perl's
comma: `-s("a", "b")` is of `b`), a file test of a file test (perl
stacks them, two tests of one file: `-f -e $n`), `-e _` (the last
`stat`'s answer, state nothing names), a file test where an operator is
wanted (`$x -e $y`), and a test with nothing after it anywhere but
where the expression ends, where it is of `$_` (D330): before `? . +`
and the rest perl reads on or not by a table of its own (`-s . "x"` is
`(-s $_) . "x"` and `-s + 1` the file `1`), refused with `write -s $_`.
Rejected: perl's own table of what a test with no operand reads, a
second D207; brackets that end the operand, which is WRONG.
**D401. What a file test gives.** `1` where it holds; perl's false (the
empty string, 0 as a number with no fault) where the file is there and
it does not; undef where the file could not be asked of, with errno
set (D405). `-s` gives the size, an Int: **0 for an empty file** (T978:
the proposal's first text had the empty string, from memory), undef
for none. The name is `open`'s (D275): undef is D48's fault, a NUL or a
character past ASCII a fault, a handle or any reference D112's fault
(perl asks the handle's file; a file test of a handle is not in). `-r
-w -x` are perl's own reading of the mode, owner and group against the
program's effective user and every group it is in, ported from
`cando`: root reads and writes everything and runs what anyone may run,
or any directory. Not the system's `access`, which asks of the real
user. **A test that fails of a name ending in a newline is a fault**
(T987: perl warns `Unsuccessful stat on filename containing newline`,
D277's rule; the line read and not chomped). Rejected: `access`.
**D402. `-s` and `-z` of a file the program has open for writing are a
fault** (`the size of a file the program has open for writing`), the
file being its device and number, not its name (D276's test): perl has
not written what the runtime has, and the other way round (T980: perl
says 0 of a file with `hello` printed to it). First a collection closes
every handle nothing holds, as perl closed each when it was dropped.
**And of the file stdout goes to**, when that is a plain file (T986;
`the size of the file the program prints to`); stderr has no buffer in
perl or here. The other six
tests do not turn on what is written. `unlink` and `rename` of an open
file are the system's, as perl's are. Rejected: flushing every handle
before the test and giving the size, a number perl does not print.
**Left open, and 21b's before it** (T990): a write handle held only by
a cycle, which perl never frees and a collection closes; see D406.
**D403. `unlink`, `rename`, `mkdir`, `rmdir`.** Brackets always (D41).
Each gives an Int, 1 or 0, and a failure sets errno. `unlink` takes one
name: an array, a list, anything list-shaped, or nothing, is refused
(perl removes each and gives how many; a loop says it, and its count is
the loop's). A directory is never unlinked: the runtime asks first and
says EISDIR, as perl does on every system (T979), where a Mac's
`unlink` would say EPERM. `mkdir(NAME)` and `mkdir(NAME, MODE)`, the
mode an Int from 0 to 07777, cut by the umask as the system cuts it; a
string, a Num or an Int outside that is a fault (perl takes `"0755"`
for 755 decimal, mode 1341). `mkdir()` and `rmdir()` are refused (`$_`
to perl). Each may be a statement alone, as `close` may. Rejected:
`unlink` of a list, whose count would be the one thing in the language
that is "how many of these worked".
**D404. A directory is read through a handle (D271).** `opendir(my $dh,
NAME)` is `open`'s shape less the mode (D274): the variable holds undef
and is given a new handle, or holds a handle, whose directory is closed
and opened again; 1, or undef and errno. **One handle is a file's or a
directory's, not both at once**: `opendir` of a handle whose file is
open and `open` of one whose directory is open are faults (T984: perl
dies of the first with errno's exit and of the second with 255).
`readdir($dh)` is the C library's `readdir`, the next name or undef;
where a list is wanted, every name left. The order is the system's and
`.` and `..` are among them, as in perl: a program sorts and skips. A
name's bytes are characters (D280). **D212, D213 and D222 hold of
`readdir` word for word, as D281 has them of `<$fh>`** (T982): a
`while`'s test that is one assigned is tested with `defined`, a file
may be called `0`; `scalar(readdir(...))` is not a `readdir` for this
(T983: perl tests it for truth). `closedir($dh)` is 1. `readdir` or
`closedir` of a handle with no directory open, and a file's operation
on a directory's handle, are faults (perl warns of each). A directory's
handle nothing holds is closed by a collection and counts toward the
256 (D282). A sub that gives a `readdir` back gives a list (D18).
Rejected: a bareword handle (D271); a list made at `opendir`, which
differs from perl when the directory changes under it.
**D405. errno, and `$!`.** A call of this step that fails sets perl's
errno (D272); one that works leaves it as it was (T977: perl run with
`$! = 77` before each of 78 calls). `$!` may be read while the last
call to set errno failed: D273's "the last `open` failed" is now "the
last `open` or the last call of 21c to fail". An uncaught `die` exits
with what they left, as with `open`'s.
**D406. 21c as built: what the review found and what is left.** (1)
The review's findings 4, 5 and 7 are in D401 and D402 above; its
ambiguities A1 to A3, A5 to A7 are the rules of D400, D403 and D404 as
written here. (2) **A test's `# file:` header names no file in a
directory**: the proposal offered it and no test wanted it; each
program makes its files. (3) **The oracle's directory is not the
program's** (T991): perl's has the test's source at `t/NAME.pl` and the
program's has nothing, since D282; a test that lists the directory it
runs in leaves `t` out, and none makes a `t`. Mending the harness is
its own change. (4) Two tests turn the collector's stress knob off
(`# env: CURLY_GC_STRESS=0`), found by breaking the runtime: with a
collection at every allocation, the collection D402 and D404 ask for
is never the one that closes anything. (5) **Not mended: a handle held
only by a cycle** (T990). perl counts references and never frees a
cycle, so its handle stays open and what was printed stays in perl's
buffer until the program ends; the collector frees the cycle and
closes the file, and a later `open` of it for reading (21b as built,
before this step) or `-s` or `-z` of it (this step) sees bytes perl
does not: WRONG, and so against the rule. Two mends are known. The
loud one: remember the file of every write handle closed by a
collection and fault on a later `open`, `-s` or `-z` of it, which
faults every program that drops a handle and reads the file, where
perl is right. The exact one: at a collection that finds an open
write handle among the garbage, count the references among the
garbage as perl counts them and free whatever reaches none, as perl
did at the drop; a handle left over is one a cycle holds, which perl
still has open, and only its file is remembered and faulted. That is
new machinery in the collector, run only when such a handle is
there, and it rests on the runtime's edges being perl's references
(a closure's captures among them), which nothing has yet held to
perl. Put to Stevan, not chosen here. (6) `open` of `/dev/stdout` and a line read is 21b's
hole of the same kind (the review's finding 4), mended for `-s` and
`-z` only.

**D413. A file whose handle for writing was dropped without `close`
is not opened again, or measured, by the program that dropped it (step
21d).** *(Stevan, 2026-12-07: "(a) to all", to the questions of the
proposal as it stood after its review. Built the same day.)* Q1:
the loud mend, not the exact one and not nothing. The exact one was
proposed first, prototyped, and ended by its review
(`briefs/step21d/review/`): counting among what one collection finds
unreached is not perl's count (T997), and three families are WRONG
with no cycle at all, where perl keeps a value alive that no variable
of the runtime's holds (T998 to T1000: a `my` in an `if`'s test, what
a test made, a `die`'s value in its `catch`). The loud one asks
nothing about when perl frees a handle. Q2: a handle for reading is
not barred. Q3: the file is barred until the program ends (T995). Q4:
the messages as proposed. Q5: no way back for a handle that never
left its `my`, for now. D276's and D402's "after a collection has
closed every handle nothing holds" goes with the build; D406's (5) is
closed by it. Left, and to be said in `DIFFERENCES.md`: T994. Rejected:
the exact mend, grown (a count at every collection with a lasting
mark, and the generator's slots kept as long as perl's), still open to
a family not yet found; leaving the WRONGs recorded.
**As built.** (1) **Q3 was put to Stevan a second time**, the build
having shown a cost the proposal had not: a sub that opens a log to
append, prints and returns with no `close` faults at its second call
(T1001), where perl runs it right; eight of 21b's tests were that
shape. The other course was to let the file be written again and bar
only reading and measuring, which keeps what a program prints perl's
and lets the file it leaves differ where perl holds the handle (perl:
`2 3 1`, the program: `1 2 3`). *Stevan, 2026-12-07: "Keep (a): bar
everything".* (2) **A file that is no more is forgotten** (the
builder's, his to overturn): `unlink` of its last name, or a `rename`
of another file over it. The system may give its number to a new file
at once, and without this a new file of the old name was barred on
this machine. perl's handle, if it has one, then writes where nothing
reads. (3) The messages: `open of a file whose handle was dropped
without close: perl may not have written it yet`, and `the size of`
the same. D276's and D402's faults of a file still open keep their
words and come first. (4) **D276 and D402 are amended**: their "after
a collection has closed every handle nothing holds" stands, and what
the collection closed for writing is then barred; D276's "frees a
handle the moment its last reference goes" is true of perl only where
no cycle, test or `catch` holds the handle, which the runtime cannot
know. D406's (5) is closed. (5) 21b's tests of each way of dropping a
handle (T700; t/6633 to t/6645, t/6900, t/6901) read the file back and
were `same` tests; each way is now a `fault` test of its own, t/7300
on, and what they guarded is seen in the fault's words: a handle a dead
slot still held is not collected, and the fault is D276's.

## The merge of step 21 into main

**D290. At the merge of step 21 (2026-11-28), D274 is D260's.** *(The
merger's default, under Stevan's standing instruction of 2026-11-27;
his to overturn.)* Step 21b made `open(...) or die LIST;` the one
statement that is two joined (D274), beside a main that had since taken
`EXPR or die LIST;`, `or return`, `or last`, `or next` and `and` for
every statement (D260). One rule is kept, D260's: after `open(...)` or
`close(...)` as a statement, what may follow is what may follow any
statement, so `open(...) or return;` and `open(...) or next;` are in
(perl runs each as written; `docs/briefs/merge-21/`), and anything else
after the word is refused with D274's message, which names both. The
`my` of `open(my $fh, ...)` is the statement's own, as D260 has a `my`
on its left. And `do { } while ($x = <$fh>);` is tested with
`defined`, as perl tests it, as `while ($x = <$fh>)` is (D212): main's
`do { } while` (D253) had not met a line. Rejected: two rules for one
shape; D274's refusal of `or return` and `or next`, which D260 had
already overturned for every other statement.

## Step 19: regexes, matching

D225 to D237 are the builder's recommendations on step 19's proposal
(`PLAN.md`, step 19), recorded under Stevan's standing instruction of
2026-11-27 ("I pre-approve all your recommendations, so do not ask me
for confirmation and just keep building"), each his to overturn.

**D225. Step 19 is cut in three: 19a the matcher and a match as a
test, 19b captures where a list is wanted, 19c `/g` where a list is
wanted.** *(Builder's recommendation, 2026-11-27.)* Each is green and
committed. Rejected: one step, too large to review at once; step 20's
`s///`, `split`, `tr` and `qr` with it.

**D226. The subset**: characters, the escapes that are characters,
`.`, classes, `\d \w \s \D \W \S` with exactly perl's characters (its
own tables, Unicode's for every string under `use v5.42`, T545, T67),
`^ $ \A \z \Z \b \B`, `* + ? {n} {n,} {n,m}` greedy and lazy, `(...)`,
`(?:...)`, `|`, `\1` to `\9`, and the flags `i m s x g`.
*(Builder's recommendation, 2026-11-27.)* Rejected for now:
lookaround, possessive quantifiers, `(?flags)`, `(?#...)`, named
captures, POSIX classes, `\p{...}`, `\h \v \R \N \X \K \G`, `\g`,
`\k`, the flags `a u l n p o xx e r c`: each a refusal that names it.

**D227. A pattern's delimiters are `/` and, after `m`, one of the four
brackets hard against it.** *(Builder's recommendation, 2026-11-27.)*
A backslash before a bracket's own closing bracket is refused. The
empty pattern is refused (T66). Rejected: every delimiter perl takes,
since an escaped delimiter that is a metacharacter becomes the
metacharacter (T541).

**D228. A match's captures reach the program only as the list it
gives where a list is wanted; `$1` and its kin are not in.**
*(Builder's recommendation, 2026-11-27; DESIGN's open item 11.)* `$1`
to `$9`, `$&`, `` $` ``, `$'`, `@-`, `@+` and `%+` are refused.
Rejected: `$1` as perl has it (T554: it outlives its block and a
failed match keeps the last one's); `$1` only in the block of an `if`
whose test is the match (machinery a later step can add without
changing anything here); `%+` (with named captures, step 20).

**D229. A pattern has no variable in it.** *(Builder's
recommendation, 2026-11-27.)* A `$` that is not last in the pattern or
before `)` or `|` is refused (T550), and so is any `@`, a `$` or `@`
in a class, and the case escapes `\Q \E \U \L \u \l`. Rejected:
`\Q$x\E` as literal text (it comes with `qr`, step 20).

**D230. `/i` is ASCII's.** *(Builder's recommendation, 2026-11-27.)*
A character past ASCII in a pattern under `/i` is refused, and a
match under `/i` of a string that holds one is the fault `a match
without regard to case of a string with a character past ASCII`, as
`uc` and `lc` past ASCII are faults. Rejected: perl's folding, by
Unicode's tables, one character to two (T546).

**D231. What the matcher never has to decide as perl does**: a
quantifier on what can match the empty string is refused (T552), and
a capturing group inside a repeated group is refused unless it is the
repeated thing itself and holds no other group. *(Builder's
recommendation, 2026-11-27.)* perl forgets a group's value when a
later time round a loop takes another branch (T540). Rejected:
copying perl's `CURLYX` and `WHILEM` rules.

**D232. The step limit**: a match operation that runs more than
10,000,000 instructions of the matcher is the fault `pattern match
too long`, `/g`'s whole list counted as one. *(Builder's
recommendation, 2026-11-27.)* perl's shortcuts finish some patterns
at once that a plain backtracking machine cannot (T555), so the
language is loud where perl is not. Rejected: perl's shortcuts (a
super-linear cache, the longest fixed substring); no limit.

**D233. `/g` only where a list is wanted, and not with `!~`.**
*(Builder's recommendation, 2026-11-27.)* `pos` and `\G` stay cut, so
a list `/g` always starts at the beginning (T543).

**D234. What stands left of `=~` and `!~`**: one value; an array, a
hash or a list is refused, and so is an unbracketed `!` before it
(T547), and a pattern anywhere but on the right of one: a pattern
alone, matching `$_`, is written `$_ =~ /.../` (D85). *(Builder's
recommendation, 2026-11-27. A pattern alone is taken in by D330.)*

**D235. What a match is worth** (T548): where one value is wanted a
boolean (D47), `!~` its opposite and always one value; where a list
is wanted, `(1)` or `()` with no group, the captures (undef for a
group that took no part) or `()` with groups, and under `/g` every
match's. A match with two groups or more, or `/g`, is list-shaped
(D18). *(Builder's recommendation, 2026-11-27.)*

**D236. A pattern's limits**: a count is at most 32766, and blanks
in a quantifier's braces, `{,n}`, and a `{` or `}` that is no
quantifier's are refused (T542). A pattern's program is at most
100,000 instructions. *(Builder's recommendation, 2026-11-27.)*

**D237. `/x`**: blanks (space, tab, newline) and `#` comments are
dropped between the pieces of a pattern, outside a class; `\ ` and
`\#` are themselves; a blank between a quantifier and what it repeats
is allowed, as perl has it. The characters past ASCII that perl's `/x`
also drops (U+0085, U+200E, U+200F, U+2028, U+2029) are refused in
any pattern. *(Builder's recommendation, 2026-11-27.)*

**D238. What the review of step 19 and its build changed.**
*(Builder's recommendation, 2026-11-27, under the same standing
instruction.)* The review was the builder's own pass, no fresh agent
being available to spawn: a generator of random patterns and subjects
held to perl (`briefs/step19-review/patterns.py`). It found two shapes
where perl warns or dies and the compiler took the pattern: `{n}?`
(T556) and `--` first in a class (T557), each refused now. The build
found two places where the proposal refused what perl reads plainly:
a `$` before a blank or a `#` under `/x` is an anchor (T558), and a
backslash before a bracket of the delimiter's kind is the character
itself (T559), so D227's refusal of it is dropped. Rejected: perl's
range from `-` (one more rule to say for one shape nobody writes).

**D239. What the independent review of step 19 changed.** *(The
reviewer's defaults, 2026-11-28: a reader who did not write the step,
`briefs/step19-review/README.md`. Each is Stevan's to overturn.)* Two
programs printed what perl does not, and both are refused, since
agreeing would mean copying something of perl's nobody wants: `**`
after the pattern of `=~` or `!~`, which binds tighter and makes the
right side a pattern matched against `$_` (T561); and `\N{U+...}`
before a blank or `#` in a class under `/x`, where perl skips the
blank (T567). Six shapes that perl warns of or dies at, and the
compiler took, are refused: a `!~` match unbracketed on the left of a
match (T560); `\x` and one hex digit, wherever it stands (T562; perl
is silent only at the pattern's end); `$#` under `/x`, which D238 had
taken for an anchor before a comment (T563); a count with a leading
zero (T564); a class that looks to perl like a POSIX class without
its brackets (T565); a negated class that leaves no character (T566).
The rule for T565 is wider than perl's guess, which is by likeness to
the names of its classes: a class with `:`, `=` or `.` twice, or with
one of them and three letters in a row, each unescaped, is refused,
so `[aeiou.]` is refused where perl is silent, and `[aeiou\.]`,
`[\w.]`, `[a-zA-Z.]` and `[.,:]` are in. Rejected: perl's own guess
(it is a page of regcomp.c and moves between versions); refusing every
`:`, `=` and `.` in a class (`[\w.]` is everywhere). **And one place where
perl has two answers by a string's past** (T569, found by the
generator once in 300,000 matches): after a lazy quantifier before a
character past U+00FF perl 5.42 runs the next quantifier lazily too,
when it keeps the subject as bytes, and not for an equal string kept
as UTF-8. A string here has no past (D36, D40), so a pattern with a
lazy quantifier and a character past U+00FF written in it is refused:
blunter than the bug, which needs the one hard before the other, and
simple to say. Rejected: copying either of perl's answers.
`briefs/step19-review/pasts.py` asks perl of every pattern the
compiler takes, as bytes and upgraded, and finds nothing else. **And
one place where perl 5.42 is simply wrong** (T570): for a count of
one string, `a{2}`, inside a group repeated at least twice, after
something of any length, its optimiser looks for a string the match
need not hold, and `"b&aaaa" =~ /b+&(?:a{2}){2}/` is false. perl is
the referee (D2), so the pattern is refused, whatever stands before
it: `(?:aa){2}` says it, and `(?:\d{2}:){2}` is in, a count of a
class being right in perl. Rejected: matching it rightly (it would
print what perl does not); copying the optimiser. A later perl may
mend it, and the refusal can go then. **Left
to Stevan, with nothing changed**: the step limit (D232) is met by plain
patterns, since a match that fails and begins with a repeat is
quadratic in this matcher: `/x+y/` faults on a run of about 2,250
`x`, `/\s+$/` on a few thousand blanks not at the end (T568); and
since the limit does not grow with the string it bounds the string:
`/(\w+)/g` faults on 4.5 MB of words and `/needle/` on twelve million
characters. The ways out, none taken: try each start only where the pattern's first
character can stand; a limit that grows with the string; perl's own
shortcuts.

**D240. The matcher remembers where it has been.** *(Builder's
recommendation under Stevan's standing instruction of 2026-11-27, his
to overturn; 2026-11-28, the answer to D239's note and T568.)* The
compiler puts a `MARK` wherever more than one way leads in a pattern's
program: after the last of a row of alternatives, at the top of a
loop, after the optional part of a count. The machine keeps a bit for
each mark at each byte of the subject, sets it on coming there, and
fails at once on coming there again: the first time ended in failure,
or the machine would not be back, and with no backreference in the
pattern the rest of the program cannot tell how it was come to. It is
the same machine trying in the same order, so the match it finds and
its captures are the ones it found before; what it gains is that every
instruction runs at most once at each byte, and a match takes time in
proportion to the pattern times the string. **Nothing is remembered
for a pattern with a backreference** (T572: a capture differs by the
way taken). **Between the matches of a `/g`** what was tried at the
byte the last match ended at is forgotten, and the rest kept (T573).
The memory is `marks x (bytes + 1)` bits, made when a mark is first
come to: at once when it is at most 4 KB, otherwise after 1,024 steps
of the match, never past 64 MB, and not when the cap has no room
(D243); without it the machine tries every way as before, the answer
the same. **`CURLY_RE_PLAIN=1`**, a fourth environment variable a
compiled program reads, is for the tests alone: the matcher with none
of D240 to D242, to hold the matcher with them to
(`briefs/step19-limit/onoff.py`). Rejected: a matcher that does not
backtrack, Pike's or a DFA (a second engine beside the first, which
backreferences still need, and perl's priorities and captures to be
argued for it and tested against the first for ever); perl's own
facts about a pattern, a string every match must hold and a least
length (the analysis has to be exactly right for every construct, it
mends `/x+y/` and not `/\s+$/` or `/(?:a|aa)*$/`, and it is where perl
5.42 itself is wrong, T570); remembering at every instruction (eight
times the memory for the same bound); a memory made before the match
begins (a megabyte asked for by a match of five steps over a long
string); a fault when there is no room to remember (a match that is
short would fault for a memory it never needed).

**D241. A greedy repeat of one character is a run.** *(Builder's
recommendation, 2026-11-28, as D240.)* `X*`, and the `X*` of `X+` and
`X{n,}`, greedy, X a character, `.` or a class, is one instruction,
`RUN`: it takes as many as there are and pushes one frame, the first
and the last place it may give back, and a failure after it gives back
one character and tries the rest again. It was a `SPLIT`, X and a
`JMP`, a frame of sixteen bytes a character: `/^a*$/` on ten megabytes
held 160 MB of stack. The order of trying is the same, the most
first. A run has a mark (D240), set at every place it passes; coming
to one that is set, it ends a character short, since what follows
failed from there on. Rejected: the same for a lazy repeat (its stack
does not grow) and for a repeat of a group (a frame or two a time
round stays: `/(?:a|b)*c/` is 24 bytes a character, and is the row of
the measurements to dislike); making a class of `a|b` as perl does (an
analysis, and T570 is what an analysis can do).

**D242. Two skips of starts.** *(Builder's recommendation, 2026-11-28,
as D240.)* A program that begins with `^` not under `/m`, or `\A`, is
tried at the string's start and at no other; one that begins with a
character, not under `/i`, only where that character's first byte
stands. Each is one comparison of the program's first instruction, no
analysis, and each skips only a start whose first step would fail.
With D240 they change no bound: `/needle/` on ten megabytes takes
0.03 s with the skip and 0.2 s without. Rejected: a set of first
characters for a class, an alternation or an optional first piece; a
string the match must hold; a least length; an anchored end (D240 has
why).

**D243. The matcher's memory is counted against the cap.** *(Builder's
recommendation, 2026-11-28; the review's second note.)* The stack,
the captures, the matches of a `/g` and what is remembered are
malloc'd as before and counted against `CURLY_HEAP_CAP` while they are
held (D65), after a collection if the cap is met; a stack that cannot
grow is the fault `out of memory`, and a memory there is no room for
is gone without (D240). Before, a match could hold 160 MB that the
cap never saw. Rejected: a limit of its own on the stack (the cap is
the one limit on what a program holds).

**D244. The step limit grows with the string and the pattern.**
*(Builder's recommendation, 2026-11-28; amends D232.)* A match
operation may run 10,000,000 steps and 4 more for each word of the
pattern's program at each byte of the subject; past that it is the
fault `pattern match too long`, `/g`'s whole list counted as one. A
constant was a limit on the string: `/needle/` faulted on twelve
million characters. With D240 a pattern with no backreference cannot
reach the limit, taking at most one step for each word at each byte in
each search; so **what faults is what is still more than linear**: a
pattern with a backreference that tries many ways (`/(y?)x+\1z/` on
12,000 `x`), and a pattern with more marks, on a longer string, than
64 MB or the cap can remember, when it fails after a repeat. A fault
there may come after minutes, the limit being in proportion to the
work a match that ends well may need. Rejected: no limit (a match
with a backreference can take for ever); a limit by the clock (D12: a
program's faults are the same on every machine).

## The merge of step 19 into main

**D291. At the merge of step 19 (2026-11-28), D245's fault holds for a
match under `/g` given back to a call for nothing.** *(The merger's
default, under Stevan's standing instruction of 2026-11-27; his to
overturn. T721.)* A call that wants nothing hands no context on, and
perl works a match under `/g` out there for one value: it matches once
and leaves `pos` where the match ended, so the next match of that
string starts there (`sub f() { return $s =~ /a/g } f(); my @l = $s
=~ /a/g;` finds 2 of `aaa`'s 3). Step 19 cut `pos` (D233) and refused a
`/g` match where one value is wanted, but never met main's D245, whose
code built a call for nothing's value as a list; the merged tree found
3. What is done: where D245's fault is raised for a range, `(LIST) x N`
or `reverse` given back to a call for nothing, it is raised for a match
under `/g` too, before any of it is worked out, with a message of its
own (`voidGlobal`, shapes.ts; 6905). Rejected: perl's `pos`, kept for
this one shape (D233 cut it); refusing every sub that gives back a `/g`
match (whether a call wants nothing is known only as it runs).

**D300. What is done about the independent review of step 17a: three
refusals of names.** *(The reviewer's default, under Stevan's standing
instruction of 2026-11-27; his to overturn. `briefs/step17a-review/`;
T730, T732, T734.)* (a) `$self->&NAME` in the my method NAME itself, a
sub with no name written there too, is refused: perl 5.42 does not see
a `my method` in its own body (a `my sub` it does), and dies `Undefined
subroutine` when the call is made, where the build called it. A method
that calls itself is a `method`. (b) A method, a reader or a writer is
not named `_` or `SIG`: perl keeps both names in `main` whatever the
package, as it does the file handles' names, which D178 refused
already, so the class never has the method and the call dies. (c) A sub
with `::` in its name, `sub A::f`, is refused (D19): the compiler wrote
C that did not compile. Rejected: for (a), agreeing with perl by a
fault when the call is made, which would be a fault no program could
want; calling it, as a `my sub` would be, which is what perl may come
to do and does not do now.

**D301. An empty method with no signature, called where a list is
wanted, is a fault.** *(The reviewer's default; his to overturn. T731.)*
`method hook { }` gives perl 5.42 the object back where a list is
wanted, and the object and every argument when it is handed some;
where one value is wanted it gives undef, and called for nothing it
does nothing. It is what an empty method leaves of what it was handed,
and no program means it: with a signature, `method hook() { }`, or
with `return`, the method gives nothing, as an empty sub does. The
build gave nothing. **What is done**: the fault `P->hook is an empty
method with no signature, called where a list is wanted: perl gives
the object and the arguments back; write return in it`, raised by the
method, at its own line; for nothing and for one value it runs, as
perl has it, so a hook a subclass fills in stays what it is. Rejected:
giving the object and the arguments back, as perl does (to copy a
defect a later perl may mend); refusing every empty method with no
signature as the program compiles (the hook called for nothing is
what such a method is for).

**D302. D76 holds for the items of `[ LIST ]` and `{ LIST }`.** *(The
reviewer's default; his to overturn. T733; a WRONG since step 13a.)*
perl puts the items of a new array or hash on its stack as it does a
list's, the variables themselves, and copies them when the container
is made, after every item is worked out: `[$x, ($x = 'y')]` holds `y`.
Step 13a's walk never looked at them, and the build copied each where
it stood. **What is done**: `checkOrder` runs over the items of an
`anon` as over a list's, scalars named, so a later item that can
change what an earlier one names is refused, through a sub, a method
(D172), `new` (D178) and a reference (D163) too. Rejected: reading
the items late (the container would have to keep places, and D76
refuses the same shape in a list).

**D303. `substr` of two or three arguments names its string wherever a
scalar variable is named, and among a call's arguments.** *(The
reviewer's default; his to overturn. T735; a WRONG since step 8.)*
Where perl may assign to a value or hand it on, `substr` is not the
piece's text but the piece of the string itself, read when it is
read: among the arguments of a sub, a method, `new` (at its field's
turn) and a call through a reference, through `? :`, `&&` and `||`
there; in the list of a `for`, a `map` or a `grep`, and in what `grep`
hands on; among the arguments of `sprintf` and `printf` (which may
assign to an argument, `%n`). So `two(substr($v, 0, 2), ch())` prints
what `ch` left in `$v`. The language reads `substr` where it stands,
and has no piece of a string to hand on. **What is done**: for D76's
walk `substr` names what its first argument names wherever a scalar
variable would be named (a list's items), and among a call's arguments
whether or not they are built as a list; a later part that can change
the string, or a default that runs before the argument is read, is
refused. That is stricter than perl in a plain list, `join`, `print`,
`push`, `[ ]`, `sort` and `reverse`, where perl's `substr` is a value:
one rule, and the cost is a `my`. Rejected: a table of which lists are
places to perl (it is perl's implementation, by operator, and would
have to be kept); a piece of a string as a kind of place (machinery,
for a program nobody writes on purpose).

**D304. A brace first in a hash's key, or first in the brackets hard
after `sort`, `say`, `print` or `printf`, is a new hash only where
perl's guess makes it one.** *(The
reviewer's default; his to overturn. T736; taken, and not Perl, since
step 13a.)* D113 has a brace where a value may begin as a new hash.
perl does not: first in a hash's key, `$h{{ ... }}`, and first in the
brackets, however many, that stand hard after a list operator it reads
for a block or a file handle (`sort((`, `say((`), it guesses, and
takes a hash only when a word or a string and a comma begin it; `$h{{
$x => 1 }->{k}}` is a syntax error. D113 refused `say {` and `say({`
already. **What is done**: a brace in either place is a new hash
only where perl's guess says so and the language can tell: `}` next,
or a word, a whole number or a string and then `=>` on its line, or a
comma if the word does not begin with a small letter; anything else is
refused, and `+{ ... }` says it. (Step 13a's own tests have `say(({a =>
7})->{a})`, which stays.) Rejected: refusing every brace there (it
refuses what perl compiles, and the model's tests had it); taking
perl's guess for a block there, which nothing in the language could
then be.

## The second fuzzer

*(At the merge of the second fuzzer with the independent review of 17a, 2026-11-29: D320 and D321 below are the fuzzer's records of the two findings that review made the same day, T733 and T731. The code is D302's and D301's, one rule each, and the fuzzer's tests 7400 to 7405 hold it with those decisions' messages.)*


*D320 on are the builder's defaults (2026-11-28, in the worktree
`fuzz2`), from what the extended differential fuzzer found
(`briefs/fuzz/`), under Stevan's standing instruction of 2026-11-27;
each his to overturn.*

**D320. A later item of `[ ]` or `{ }` may not change what an earlier
item names, as for a list (D76).** *(The builder's default; T780.)*
perl builds an anonymous array or hash from the items as they stand
when the last is worked out: a variable among them, or what stands for
the variable itself (an assignment, `//=`, `++$x`), is read then, so
`my $r = [($x //= 1), ($x = 5)];` holds `5 5`, and `[$y, f()]` with
`f` assigning `$y` holds what `f` left. D76's walk was run for a list
in brackets and not for the items of `[ ]` and `{ }`, which the parser
keeps without one, and the compiler copied each item as it came: `3 5`.
Found by the first run of the fuzzer on main, seed 3000017, as a WRONG
(`.8401` where perl printed `.101`). What is done: `checkOrder` is run
over an `anon`'s items as over a list's (checker.ts), so the program is
refused with D76's message, naming `this array` or `this hash`
(7400 to 7402; 7403 what stays in). Rejected: reading late as perl
does (the walk already refuses the same shapes in a list, and the
answer is one only perl's aliasing explains).

**D321. An empty method with no signature is a fault where a list is
wanted.** *(The builder's default; T781.)* perl compiles `method m { }`
with the unpacking of `$self` as its one statement, and gives that
back: the object, where a list is wanted (`say "each ", $o->m;` prints
`each A=OBJECT(0x...)`), and undef where one value is. With a
signature, `method m() { }`, and for a sub, the value is the empty
list, as the language has it (D79). The language gave the empty list:
found by the fuzzer, seed 4001046, a WRONG. What is done: such a
method's body faults where a list is wanted, `A->m has an empty block
and no signature, which perl gives back as the object where a list is
wanted`, at the method's line (codegen.ts, `genSub`); for nothing and
for one value it is as perl has it (7404; 7405 what stays in).
Rejected: agreeing with perl (an object out of a body with nothing in
it, a quirk of how perl unpacks `$self`, which D179 does not want
repeated); refusing the empty method (a stub a subclass overrides is
common, and called for nothing it is right).


**D322. The review of 2026-11-29: its defects are fixed by the rules
already decided, and the list-shaped refusals are Stevan's.** *(Stevan's,
2026-11-29, on `docs/briefs/review-2026-11-29.md`: refuse W1 to W3 now and
revisit agreeing with perl later; the documents are cleaned up; the
structural refactors (S3 to S9) are deferred.)* A call's argument or a
list slice's one index that is a match or a readline is list-shaped to
the code generator and was not to the checker, so a later argument could
change an earlier scalar that perl reads late (`f($x, ($x = 5), "ab" =~
/(a)(b)/)` prints `5 5 a b` under perl and `1 5 a b` here; `(5,6,7)["2 0"
=~ /(\d)/g]` is 5 under perl and 7 here). What is done: the checker uses
the code generator's list shape, so D76's rule refuses the later change
and D57's kin refuse the slice (T-numbers in the commits that do it).
Rejected for now: reading the scalar late as perl does (the code
generator would take the places of a list built from a match, a larger
change, and the project prefers it, so it is the follow-up); no fault
for it at run time (a refusal is what D76 already gives). The runtime's
out-of-bounds read in `rindex` and the signed overflow in `$#a =` are
bugs of the implementation, fixed to what perl does, and decide nothing.


**D323. Class methods: a `sub` in a class's block, called on a class.**
*(Stevan, 2026-11-29: "Add class methods, then finish the port", after
the grey-static ports found D171 their largest cost: 9 class methods in
the streams, 14 in the numeric classes. The shape below is the
recommendation he asked to be built, his to overturn.)* Amends D171 (a
class's block holds `sub` too) and D173 (`new` on one more invocant).
What perl does, run under 5.42 (claims17.py, `D323-...`; TRAPS T785 to
T790, the review's): a `sub` in a
class is a sub of the class's package; `T->of(3)` calls it with `"T"`
first, `M->of` with `"M"` where `M :isa(T)` and only `T` has it, and the
class's name is a string (`ref` gives the empty string); `$class->new`
makes an object of the class it names; `__CLASS__->of` in a method
passes the object's class; `$obj->of` passes the object;
`T->m` of a method `m` dies `Cannot invoke method "m" on a non-instance`; a field
in such a sub, and `__CLASS__`, do not compile; a bare `of(...)` in the
class is a call of the sub with no class first; a `sub` and a `method`
of one name are one sub, redefined with a warning.
What is decided:
- **Where it stands.** `sub NAME SIGNATURE BLOCK`, or with no signature
  (D105), in a class's block. Its body sees no field, no `$self` and no
  `__CLASS__` (perl does not compile them), and the rules of a named
  sub's body otherwise, D178's among them (a bare call in a class is
  refused).
- **How it is called**, and nothing else: `NAME->m(...)`, NAME a class
  of the program, the sub found along `:isa` as the program compiles,
  NAME given first; `__CLASS__->m(...)` in a method, an `ADJUST` or a
  field's default, the object's class's name given first;
  `$c->m(...)`, where `$c` is the first parameter of the class method
  being run (the declaration itself, in a sub with no name inside the
  class method too, not another variable of its name), its value given
  first. NAME is the class's name as declared (`main::T->m` is refused).
  The last two are found as the program runs: the class method that the
  class the name names answers to, its own or a parent's, among the
  classes at or below the one written in; the walks (D69, D76, D77,
  D172) take every such class method, a parent's too (T789). A class
  that answers to none is a fault, where perl dies "Can't locate object
  method".
- **`$c->new(...)`**, `$c` again the first parameter of the class
  method being run: the constructor of the class it names (D173's other
  forms stand: no other value names a class). The walks see it as
  `__CLASS__->new`: the defaults and `ADJUST`s of every class at or below
  the one written in (T790).
- **That parameter is read-only**, as `$self` is (D175): it always
  holds the name of a class of the program, which is what lets the two
  calls above be found. A class method whose first parameter is not a
  scalar (`@a`, `%h`) or has no name, or that has no signature, has no
  such variable; the count of its arguments includes the class's name,
  as perl's does.
- **Its name** takes a method's checks (D178: not a class's name, nor
  `N` of `C` beside `C::N`, T785; not one of perl's own method names,
  T786) and a top-level sub's (no word of perl's, D21, T28: perl warns of
  an ambiguous call, T787); a `my method`, a method and a class method of
  one name in a class are redefinitions (T409, T788).
- **A name is a method or a class method, in the whole program, never
  both** (refused): perl makes the two one sub in a class, and across
  classes D172 makes `$x->m` reach every method of its name, and the
  language cannot tell at `$x->m` an object from a class's name.
  So `$obj->of` is refused (perl passes the object), and `NAME->m` and
  `$c->m` of a method are refused (perl dies).
- **Refused besides**: `$c->SUPER::m` (later, if wanted); `NAME::m(...)`
  (T411 stands); `\&m` and a bare `m(...)` in the class (D178).
- **A sub with an empty body and no signature** gives what a sub gives,
  the empty list or undef: D321's fault is a method's alone.
*The review* (2026-11-29, before the build, given this text and perl)
found six programs that would have differed (T785 to T790): four
names a class method could take, and the classes the walks see for
`$c->m`, `__CLASS__->m` and `$c->new`. The text above is amended for
each, and the build refuses or agrees with perl on all six.
Rejected: a class method as a sub of the program with the class's name
given by hand, `stream_of(...)` (the bend the ports used, which changes
the API every caller sees); `$c` as any value that holds a class's
name, `my $d = $c; $d->new` (D173's reason stands: a class named by
what a value holds as the program runs, and the language would have to
know every string); `state` with it (D160 stands: Comparator's
singletons wait on it); calling a class method on an object, as perl
does (two meanings for one arrow, which the language cannot tell apart
before types).


**D324. `refaddr` is built: the address of what a reference is to.**
*(Stevan, 2026-11-30: "fix the refaddr gap", found by the port of
grey-static's concurrency, whose Executor tells its executors apart by
it.)* `SURFACE.md` had it In since step 17, "imported by `use v5.42`;
its number is unspecified", with no decision and no entry in the table
of builtins, so every program that used it was refused. What perl does,
run under 5.42 (claims17.py, `D324-...`): undef for undef and for any
value that is no reference; for a reference of any kind (an array, a
hash, a scalar, a sub, an object, a file handle) a positive whole number,
the same for two references to one thing and different for two things
alive at once; a named unary operator, as `reftype` is (`refaddr $r ==
refaddr $s` compares the two). What is decided: the same, the number
being where the runtime keeps the thing. The collector moves nothing, and
`==` of two references compares that same pointer, so `refaddr` agrees
with `==` by construction. The number differs from perl's and from run
to run, as perl's does, so no test prints it (as no test shows a hash's
order, D10, D14). Rejected: a number counted from 1 as each thing is first
asked for, which would print the same in every run but needs a table of
what was asked, and would still not be perl's number; leaving it out and
taking the row back to Later (the census and grey-static use it, for
identity and as a key).

**D325. Benchmarks: `make bench` holds each program of `bench/` to
perl 5.42 and times both, outside `make test`.** *(Stevan: accepted as
proposed, 2026-11-30. Committed first as D323, and renumbered on
merging main, whose D323 is class methods.)* Each program is a `.pl` file that takes its size
from `@ARGV`, with `# bench: micro` or `macro` and `# sizes: A B C` in
its first lines, and work linear in its size or nearly so.
`tools/bench.py` compiles each with the driver as a user gets it (the
program at `-O0`, the runtime at `-O1`), runs it and perl at each size
with none of the collector's knobs (D63) set, and reports CPU time
(user and system, the best of three), the ratio, peak memory, the
compile time apart from the run, and how each one's time grows with
the size, as an exponent. **Every timed run is also a test**: its
output and exit status are held to perl's, taken live at the same size,
and a run that differs counts for nothing and fails the run (D7: no
expected output comes from the compiler, and none is written down).
**A warning, not a failure**: curly's exponent more than 0.25 above
perl's, which is a cost that grows faster than perl's and a bug on any
machine; and a run past the timeout. Memory is measured by a launcher of
its own (`tools/bench-run.c`), since on Linux a child of Python never
reports less than Python's own peak. Rejected: benchmarks in `make test`
(the tests use a virtual clock and never real time, and a shared
machine's times move by tens of percent); a check that fails on a ratio
(it is the machine's, not the program's); committed results (stale on
arrival; they go to `build/bench/results.json` with the machine, the
compilers and the commit); `.expected` files for the programs (perl is
run anyway); counting instructions under cachegrind (steady, but about
fifty times slower: later, if the noise is a problem); timing the
program's C at `-O1` (not what a user gets). The first run found `.=`
copying its string every time, so that its time grows as the square of
the string's length or worse (T791).
*Amended (Stevan, 2026-11-30, asked for benchmarks of grey-static's
ports and chose Flow's scaling through its executors, two networks and
the classes generated; the kind and the check are the builder's, his to
overturn):* a
third kind, `# bench: port`, with a geometric mean of its own, for
programs made of grey-static's classes running a scenario. Each
`bench/grey-NAME.pl` is made by `tools/grey-bench.py` from
`bench/grey/NAME.pl` and the classes of the example it names, and `make
test` checks that it is (`t/checks.py grey-bench`), so that the classes
are `examples/`'s and do not drift. Rejected: copying the classes by hand
(three more copies to keep in step); a harness that joins the parts when
it runs (a benchmark would no longer be a program perl runs as it is);
benchmarks of the timers and promises of `ScheduledExecutor` (Stevan
asked how Flow scales through its executors; and `_get_next_timer`
greps every timer at each call, so many timers waiting is the library's
square in either language, not the language's).

**D326. A long result of `.=` is made in a buffer with room after it,
and the next `.=` to it writes there.** *(Stevan asked for the fix,
2026-11-30; the design is the builder's, his to overturn. Committed
first as D324, and renumbered on merging main, whose D324 is `refaddr`.)* T791: `.=`
copied its whole string every time, so a loop of appends took time in
the square of the string's length (80,000 appends, 3.1 seconds, against
perl's hundredth; a million, hours). Now a result of 64 bytes or more is
a header over a buffer of twice its length; a `.=` to a string that ends
where its buffer's bytes end, with room enough, writes the new bytes
there and makes a header of the longer length over the same bytes, and
any other copies into a new buffer. A string is still never changed
(D24): the older value keeps its own length, the bytes below it are
never written again, and a second `.=` to the older one copies, since it
would write over the newer one's. No program can tell, but by its time.
What it costs: a string's bytes are no longer followed by a NUL, so the
numeric read copies its text before `strtod` (which read on into a
longer string's digits: `"0" x 70 . "1.5"`, then `.= "7"`, read the
first as `1.57` and faulted); the collector marks a buffer through each
header of it; and memory is about twice perl's for a string built this
way. Measured (`make bench`): `bench/append.pl` from past its timeout at
a million appends to 0.23 seconds (perl's 0.06), its growth with the
size 1.06 against perl's 0.94. Rejected: a rope (every reader of a
string would walk pieces); changing the string in place when nothing
else holds it (there is no count of who holds a string, D26); the
buffer for every `.` (a short concatenation would pay for room it never
uses, and `$s = $s . $t` is rarer than `.=`); a buffer under 64 bytes
(a copy that small costs what a header does).

**D327. `shift` moves the start of an array and not its values, and
`unshift` uses the room that leaves, as perl's arrays do.** *(Stevan,
2026-11-30, on the report of `docs/briefs/perl-core/`, item T1; the
design is perl's `av_shift` and `av_unshift`, reimplemented, not ported.
Committed first as D325, and renumbered on merging main.)*
T792: `shift` moved every value behind the first down one place, so a
queue drained with it took time in the square of its length (100,000
values, 1.65 seconds against perl's hundredth; a million, minutes).
`bench/array.pl` did not show it, since its queue stays under fifty; the
report found it by reading `rt_shift`. Now an array has a count of the
unused values before its first (`front`, perl's `AvARRAY - AvALLOC`):
`shift` moves the start along by one, and the room comes back when the
array is empty or must grow. `unshift` writes into that room, and when
there is not enough makes as much again as the array holds, as perl's
`av_unshift` does, so that a loop of unshifts moves the values a few times
in all. No program can tell, but by its time and its memory (an array
built by `unshift` holds up to twice its values' room, as perl's does).
`bench/queue.pl` drains a queue from full and would have shown it. Rejected:
a ring buffer (every index would wrap, and the C that reads `items` would
change everywhere).

**D328. The collector keeps `malloc`'s blocks and its list of them, for
now: an allocator of the runtime's own waits until classes, modules and
types are in.** *(Stevan, 2026-11-30: classes (17b, 17c), modules (18)
and types (25, 26) could all move this a long way; the review is kept as
data, and the question revisited then.)* `docs/briefs/fanin/` found why
`grey-flow-fanin` grows faster than perl: each collection walks the list
of every block, which `malloc` scatters, and once the heap outgrows the
L2 nearly every block visited is a miss. A prototype in a copy of the
runtime (the perl-core report's T8, and blocks of 256 bytes or less
carved from chunks of their own size class) took `make bench` from 1.08x
of perl's time to 0.90x and halved fan-in, which still grew faster than
perl's. Rejected for now: the prototype made a design (about 60 lines;
the cap of D65, the poison knob of D63 and D322's rule to settle); the
sweep by chunk in the memory's order with arrays' storage in the chunks
too (larger; the list of blocks goes); linking jemalloc or mimalloc (a
dependency the Mac lacks, and a second allocator to trust); a larger
threshold than D66's (measured, and not the problem). What types do to
the runtime's checks, and what classes and modules do to what a program
allocates, will change the numbers the choice rests on; the brief's are
to be measured again then, not reused.

**D329. Foreign functions, a step after modules: a C library's functions
called from the language, with perl as their oracle through
FFI::Platypus.** *(Stevan, 2026-11-30, on the ML probe: FFI::Platypus as a
test-time dependency is fine; runs on a GPU are left unchecked; to be
taken further only once modules (step 18) are done, since it opens the
language to more than ML libraries.)* `docs/briefs/ml-probe/` called
ggml (a tensor engine in C) from perl 5.42 through FFI::Platypus and from
plain C, standing for the language: the same calls printed the same bits
at 1 to 4 threads, where ggml's matrix product differs from perl's own
arithmetic in 668 of 1,024 elements. The oracle holds because perl and
the language run the same compiled library, not because either computes
as the other does. What is agreed: step 18b, foreign functions, is in the
plan, to be proposed after step 18 is built; a program that calls a
foreign function is held to a perl with FFI::Platypus installed (as one
with a role is held to the roles perl, D181), which `DESIGN.md`'s "not
for CPAN" allows as a dependency of the tests, never of a compiled
program; a run on a GPU, whose sums need not be in the same order twice,
is not checked against anything, and the tests pin a CPU backend and a
thread count. Not decided, and the step's to propose: how a declaration
is written and how it erases to FFI::Platypus; the types that cross
(numbers, strings, buffers, structs by value, opaque handles), callbacks
if any; how a foreign object is freed when it is collected (D276 does it
for files); and how the engine's own errors, which may `abort()` the
process past `eval` (ggml's do), are kept from happening, by checks on
the language's side before each call. Rejected: holding numeric code to
perl within a tolerance instead (perl's own arithmetic need not be
matched when both sides call the same engine); BLAS or a GPU inside the
runtime itself (the oracle could not hold; the chat of 2026-11-30, and
the brief).

**D330. A dereference without braces, and `$_` where perl reads it
unwritten, are taken in.** *(Stevan, 2026-11-30: "Lets D108 and D85,
they are a quick fix and do not lose readability", on `examples/BENDS.md`,
where D108 was the commonest bend, 28 programs and about 89 places; the
reach of each, below, is the builder's default.)* It amends D108, D85
and D234, and changes no runtime: each form is lexed or parsed as the
form perl reads it as, which the language already had.

*Dereference.* `@$r`, `%$r`, `$#$r` and `$$r` are `$r->@*`, `$r->%*`,
`$r->$#*` and `$r->$*`; `$$r[I]` and `$$r{K}` are `$r->[I]` and
`$r->{K}`, the chain going on after them; `@$r[...]` and `@$r{...}` are
the slices `$r->@[...]` and `$r->@{...}`. The name is the reference's
alone, as perl has it (`$$r[0]` is `${$r}[0]`, never `${$r[0]}`, T246),
and may be `$_` (`@$_`, `$$_[0]`). In a string the same: `"@$r"`,
`"@$r[0, 1]"`, `"$#$r"`, `"$$s"`, `"$$r[0]{k}"`. Still refused: a third
sigil (`@$$r`, `$$$r`), which goes through the scalar a reference holds,
as `->$*->` is not in the language; a blank before a subscript (`@$r
[0]`, which perl reads as the slice); an arrow after (`@$r->[0]` dies or
does not compile; `$$r->[0]` goes through the scalar); `%$r{...}`, a
slice of keys and values (D108); `::` after the name, a variable of
another package to perl; and `$$s` first after `say`, `print` or
`printf` with a blank and a value after it, which perl takes for a file
handle (`print $$s "a"`, as T26 has it for `$s`). After a value `%$r` is
the modulus, to perl as here. The subscript after braces (`${$r}[0]`,
`@{$r}[0]`) stays cut: it was not asked for, and is the parser's work,
not the lexer's.

*`$_`.* A named unary operator perl gives `$_` when it has no argument
(`length`, `uc`, `lc`, `ucfirst`, `lcfirst`, `quotemeta`, `ord`, `chr`,
`defined`, `ref`, `int`, `abs`, `sqrt`, `sin`, `cos`, `exp`, `log`,
`hex`, `oct`; `topic` in `names.ts`) reads `$_` when nothing stands
where its argument would: before `;`, `)`, `,`, `}`, `]`, the end of
the file, or a statement's modifier. Before an operator it is refused
(`length == 1`, `defined ? ...`, `ref eq ""`): perl reads on for an
argument where it can (`length / 2` is a pattern, `int + 1` is
`int(+1)` and warns), and the list of where it cannot is long and
perl's. `say` and `print` with nothing to print print `$_`, to `STDERR`
or `STDOUT` too; `printf` is refused, its format being a literal
(D124), and so is a block that gives a handle and nothing after it,
which perl does not compile. `map EXPR, LIST` and `grep EXPR, LIST` are
the block with that one expression in it; a bracket first is refused,
where perl takes the brackets for all of `map`'s arguments (T180), and
so is `=>` after the expression: `map $_ => 1, @a` is the expression
`$_` over the list `(1, @a)` to perl, which is never what was meant. A
pattern alone is `$_ =~` that pattern, with every rule of D229 to D235.
A named unary operator with a pattern written `/.../` after it is
refused, where perl warns that it is ambiguous (T798, found by the
review); `uc(/a/)` and `uc m{a}` are taken. The `$_` read is the one
D17 has, seen where a `for`, a `map` or a `grep` gives it and nowhere
else; the refusal outside says which
builtin read it. Not taken: empty brackets (`lc()`, `say()`), `chomp;`
and `chop;` (D130 has no `$_` for them), and the builtins of
`Scalar::Util`, which take no default.

Rejected: leaving both cut (D108's "a third spelling" and D85's
"always written" were readability arguments, and Stevan weighed them
the other way); the subscript after braces with them (above); taking
the default before an operator by perl's list of what can begin a
term, for a handful of programs and a table of toke.c's to keep.
