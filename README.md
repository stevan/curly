# Curly

Curly is a cleaned-up subset of Perl 5.42 with a runtime of its own. A
program it accepts is a Perl program, and prints what `perl` prints, or
it stops loudly first: a refusal at compile time, or a `fault:` at run
time. What Perl has that Curly leaves out is never a different meaning,
only a refusal or a fault. The compiler is written in TypeScript, run by
Node as it is, and emits C that links with a small C runtime, so a
program becomes a native executable. Programs are `.pl` files.

Curly is built by Claude, an AI agent, with the process in
[esoteric-language-workbench](https://github.com/stevan/esoteric-language-workbench):
it proposes and builds, I decide, and
[`docs/DECISIONS.md`](docs/DECISIONS.md) records which is which.

## Requirements

- Node 22.18 or later
- a C compiler as `cc` (gcc or clang), and `make`
- perl 5.42, **only** to run the tests: they compare every program with
  what perl prints. Name it with `CURLY_PERL` (default `perl`). Compiling
  and running programs needs no perl.
- for the tests of programs with roles, a second perl 5.42 with my roles
  patch: `tools/perl-roles/build.sh` builds it into
  `/opt/perl-5.42-roles`. Name another with `CURLY_PERL_ROLES`.

```bash
make doctor
```

checks each tool, and fails on a perl that is not 5.42 with 64-bit
integers and doubles, or on a missing roles perl. Nothing special is
needed on macOS. (`npm install`
is needed once for `make check`, the type check, and nothing else.)

## Quick start

A program starts with `use v5.42;`:

```perl
use v5.42;
my $n = 6;
my $f = 1;
$f *= $_ for 1 .. $n;
say "$n! = $f";
```

```bash
node bin/curlyc.ts -o hello hello.pl
./hello
```

```
6! = 720
```

`curlyc` writes `hello`, and `hello.c` and `hello.rt.o` beside it. Its
exit codes: 0 compiled; 1 refused (`FILE:LINE:COL: message` on stderr,
and no executable); 2 usage, the toolchain, or a file it cannot read.

`make exe` does the same under `build/` and leaves a link in the
directory you ran it from. One runtime build is shared by every program,
and a program is rebuilt only when its source, the compiler or the
runtime is newer than the executable:

```bash
make exe SRC=examples/brainfuck.pl
./brainfuck
```

```bash
make exe SRC=examples/brainfuck.pl NAME=bf              # ./bf
make exe SRC="examples/gcd.pl examples/hanoi.pl"        # ./gcd and ./hanoi
make exe-clean                                          # build/exe and those links
```

The executables are `build/exe/NAME`; `./NAME` is a relative link to
each. It will not replace a file or directory of that name. Paths may not
contain blanks. The links show up in `git status`; `make exe-clean`
removes them. (It takes variables, not `make exe NAME file`, because make
would take the words for targets.)

**A refusal** names the place and the rule, and leaves no executable:

```perl
use v5.42;
sub first { return $_[0] }
say first(1, 2);
```

```
refused.pl:2:20: $_[ is an element of perl's own @_ or %_, which are not in the language
```

**A fault** stops a running program, after whatever it had printed, with
exit 1:

```perl
use v5.42;
my $x = 9223372036854775807;
say "before";
say $x + 1;
```

```
before
fault: integer overflow at fault.pl line 4.
```

Perl prints `9223372036854775808` there, having turned the integer into
a float without a word. Curly has no such quiet change of meaning, so it
stops. A fault cannot be caught. An uncaught `die` is its message on
stderr and exit 255, as in Perl.

## A tour

Each of these compiles with Curly, and was run under perl 5.42 to check
that the output is the same.

Classes, with `use experimental 'class';` as in Perl 5.42:

```perl
use v5.42;
use experimental 'class';

class Counter {
    field $count :param = 0;
    field $step  :param = 1;
    method next () { $count += $step; return $count; }
}

class Stepper :isa(Counter) {
    method describe () { return sprintf("at %03d", $self->next); }
}

my $c = Stepper->new(step => 5);
say $c->describe;
say $c->describe;
say ref $c, " isa Counter: ", ($c isa Counter ? "yes" : "no");
```

```
at 005
at 010
Stepper isa Counter: yes
```

Closures, hashes and references (through arrows, `$r->[0]` and
`$r->@*`, or perl's short forms, `$$r[0]` and `@$r`):

```perl
use v5.42;

sub make_counter ($start) {
    my $n = $start;
    return sub { return $n++ };
}

my $a1 = make_counter(10);
my $b1 = make_counter(100);
say join ", ", $a1->(), $a1->(), $b1->(), $a1->();

my %seen;
my @words = qw(pear apple pear fig apple pear);
$seen{$_}++ for @words;
my $data = { counts => \%seen, order => [ sort keys %seen ] };
for my $w ($data->{order}->@*) {
    say sprintf("%-6s %2d", $w, $data->{counts}{$w});
}
```

```
10, 11, 100, 12
apple   2
fig     1
pear    3
```

`die`, `try`/`catch`, `sprintf`:

```perl
use v5.42;

sub parse_age ($s) {
    die "not an age: $s\n" unless $s eq "0" || $s ge "1" && $s le "9";
    return $s * 1;
}

for my $in ("7", "x") {
    try {
        say "age ", parse_age($in);
    }
    catch ($e) {
        chomp $e;
        say "caught: $e";
    }
}
printf("%5.2f|%-5s|%05d|%x\n", 3.14159, "ab", 42, 255);
```

```
age 7
caught: not an age: x
 3.14|ab   |00042|ff
```

Where to read on:

- [`docs/LANGUAGE.md`](docs/LANGUAGE.md): the language as it is, for
  someone writing programs in it.
- [`docs/DIFFERENCES.md`](docs/DIFFERENCES.md): where it differs from
  Perl, by how much a Perl programmer will notice.
- [`docs/SURFACE.md`](docs/SURFACE.md): Perl construct by construct: in,
  a fault, later, or cut.
- [`examples/`](examples/): 64 programs, each with the output perl gives
  (`NAME.expected`). [`examples/BENDS.md`](examples/BENDS.md) lists what
  had to be written differently from Perl to get them through, and what
  that cost.

## What is in and what is not yet

In: numbers (64-bit integers and doubles, perl's rules for which one an
operation gives), Unicode strings, `my` variables, loops, subs with
signatures, arrays, hashes, references (to arrays, hashes and scalars),
closures, `map`, `grep`, `sort`, `join`, `sprintf`/`printf`, here-docs,
`die`/`try`/`catch`, `warn`, numeric and bit operators, `rand` and
`time`, classes (`class`, `field`, `method`, `:param`, `:reader`,
`:writer`, `ADJUST`, `:isa`), roles (`role`, `:does`), modules
(packages, `use` of the program's own files, and imports), regex
matching (`=~`, `!~`, captures in a list, `/g`), substitution, `tr` and
`split`, input and files (`<STDIN>`, `@ARGV`, `%ENV`, `exit`, `open`,
`close`, `<$fh>`, `print $fh`, `$!`, file tests and directories),
`gmtime`, `localtime` and `sleep`, and gradual types (`my Int $n`, and
typed parameters, returns and fields), checked when the program is
compiled where they can be, and as it runs where they can't.

Left out by design: `@_` (use signatures), `local`, `eval` (use
`try`), `DESTROY`, and anything where Perl would warn (Curly faults
instead). The reasons are in `docs/DIFFERENCES.md`.

Not yet: the core modules (`List::Util` and the rest), `qr` and named
captures, foreign functions, the prelude, and from step 26 on, types
put to work, the metaobject protocol, concurrency and tooling. The
authoritative list, with what each step added, is `docs/STATUS-LOG.md`
(the short state is in the Status section of [`CLAUDE.md`](CLAUDE.md)), and the plan is [`docs/PLAN.md`](docs/PLAN.md).

## Running the tests

```bash
make test
```

runs the unit tests, the golden tests (`t/NNN-name.pl` with its
`.expected`, each run with the collector under stress) and the checks
that hold every test to perl 5.42; about six minutes on four cores. Also:

```bash
make sanitize     # the golden tests under clang's UBSan and ASan; after any runtime change
make census       # about two minutes: other people's Perl programs, compiled and compared with perl
make golden-clang # the golden tests with clang as the C compiler
```

`make exe-clean` and `make clean` remove build output; the other targets
are listed at the head of the `Makefile`.

## Layout

| Path | |
|---|---|
| `bin/curlyc.ts` | the driver |
| `compiler/src/` | one file per pass: `lexer`, `parser`, `resolver`, `checker`, `codegen`; `names.ts` is the one table of names |
| `runtime/` | the C runtime: values, the collector, arrays, hashes, references, classes, `die` |
| `t/` | golden tests, the oracle check, models that write expected output, the census |
| `examples/` | programs for a reader to try |
| `docs/` | language, design, decisions, plan, traps |
| `exp/`, `tools/decisions/` | kept from the workbench's template: its experiments on a calculator language, which `docs/MODELS.md` cites (with `docs/PROCESS.md` and `docs/REPORT.md`, also the workbench's), and the decision-log browser |

## How it is developed

perl 5.42 is the oracle: every expected output is produced by perl, never
by the compiler, and a program that runs, does not fault and prints what
perl does not is a bug (called WRONG) whatever else is true. The
decisions, with who made them and what was turned down, are in
[`docs/DECISIONS.md`](docs/DECISIONS.md); the programs where the obvious
implementation would be wrong, each run under perl, are in
[`docs/TRAPS.md`](docs/TRAPS.md); the build order is in
[`docs/PLAN.md`](docs/PLAN.md). [`CLAUDE.md`](CLAUDE.md) holds the
standing instructions for the agent that builds it, and the current state.

## Background

Curly is a second attempt at the question
[`stevan/pp`](https://github.com/stevan/pp) asks (if it looks, smells and
tastes like Perl but is not `perl`, is it Perl?), built with the process
in `docs/PROCESS.md` of
[esoteric-language-workbench](https://github.com/stevan/esoteric-language-workbench):
one feature a step, a person decides, and every expected output comes
from somewhere other than the compiler.
[`docs/BACKGROUND.md`](docs/BACKGROUND.md) credits the projects it
learned from: Chalk, perl5-son, Opal, Allium and Crayon. perl's own
`pp_sort.c` is ported in `runtime/sort.c`, under perl's terms (D82).

## Licence

Copyright (c) 2026 Stevan Little. Released under the Artistic License,
the version perl itself is released under (`Artistic-1.0-Perl`); the
text is in [`LICENSE`](LICENSE), and [`NOTICE`](NOTICE) says what comes
from elsewhere: `runtime/sort.c`, a port of perl's `pp_sort.c` that is
compiled into every program; the roles patch in `tools/perl-roles/`;
and the census's probes in `t/census/run/`, each under its own terms.
