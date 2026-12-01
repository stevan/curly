# The referee of representations

perl 5.42's `class` has no representations: `class X :repr(ARRAY)` is
`Unrecognized class attribute repr` (T832). Perl has had them since
5.000, as a reference blessed into a package. So the referee of step 17c
(D338) writes each class with a representation as the package of blessed
references it means, and perl 5.42 runs that. **What such a class means
is this translation**; the decisions it carries out are D339 to D341.
`t/checks.py`'s oracle sends every golden test with a class whose
representation is named through it (and `make oracle` writes such a
test's `.expected` from it); `make checks` runs `check.sh`.

| File | |
|---|---|
| `translate.pl` | `perl translate.pl FILE.pl > OUT.pl`: the program, its classes with `:repr` (and their subclasses) written as packages, every other line as it was; exit 2 and a message for what it cannot translate exactly |
| `run.sh` | `run.sh FILE.pl [ARGS]`: translated, then run by `$CURLY_PERL`, or by `$CURLY_PERL_ROLES` when the program declares a role (D334) |
| `check.sh` | The referee's own tests, below |
| `t/` | `NAME.pl` beside `NAME.plain.pl`; `refuse-*.pl`; `dies-*.pl` |

## What a class with a representation becomes

```perl
class Stack :repr(ARRAY) {                 package Stack { BEGIN { __REPR__::declare(q[Stack], q[ARRAY], undef) }
    ADJUST { ... }                             BEGIN { __REPR__::adjust(__PACKAGE__, sub { my $self = shift; ... }) }
    method push (@i) { ... }                   BEGIN { __REPR__::method(__PACKAGE__, q[push], sub ($self, @i) { __REPR__::check(...); ... }) }
    my method m ($x) { ... }                   my sub m ($self, $x) { __REPR__::check(...); ... }
    method n { $self->&m(1) }                  BEGIN { __REPR__::method(..., sub { my $self = shift; check; m($self, 1) }) }
}                                          }
```

- **`new`** (one, `__REPR__::new`, installed in the root class) copies
  its arguments into a fresh `\(my $v = $_[0])`, `[@_]` or `{@_}`, or
  wraps the code given in `sub { goto &$f }`; dies for a wrong count, an
  odd count or a key twice of a hash's, or no code for `CODE`; blesses
  it; then runs every `ADJUST` from the root class down. The language
  faults where the referee dies here (D340).
- **A method** is installed into its package once the whole program is
  compiled (an `INIT` block), not declared as `sub NAME`: perl warns
  `Ambiguous call resolved as CORE::keys()` at a `keys %h` that follows a
  `sub keys`, and not one that follows a `method keys` (T831). Its first
  argument is checked as perl's `method` checks it, with perl's words.
- **`__CLASS__`** in a method or an `ADJUST` is `(ref $self)`; a lexical
  method's call `$x->&m(...)`, chained or not, is `m($x, ...)`.
- **Line numbers are kept**: each rewrite is on the line of what it
  replaces, and a `#line 1 "FILE"` follows the support code, so every
  message perl gives names the program's own line.

## What it refuses

A heredoc, POD, a `class` with a representation that is not at the top
level or has no block, `:repr` beside `:isa`, a name other than the four,
`field` or `:does` in such a class or a subclass of one, a `method` of a
shape other than `method NAME (SIG) {` and `method NAME {` (over lines
or not), `__CLASS__` outside a method's signature or block or an
`ADJUST`, or in a sub within one (perl's `class` refuses that too), a
`->&` call whose invocant is not a variable, and two rewrites over one
place. Its `new` dies for an instance as invocant (D173), and for an
undef or reference key of a hash (D341). The language refuses the
first set by D339; the rest are the scanner's limits, which a test's
program can write around. Its scanner knows strings, comments, `$#`,
the quote-like operators and a `/` after an operator; a program that
fools it is refused by the bracket count or fails `check.sh`.

## Its words

The language faults where the referee dies, so its words reach no
`.expected` (D341, finding 9 of the review): a signature's count
includes `$self`, the non-instance message names no line, and the
support code's own warnings name `repr-referee support`.

## Its tests

`check.sh` (and `CURLY_PERL`, default `perl`) runs:

- each `t/NAME.pl` and `t/NAME.plain.pl`, the second written by hand as
  the blessed packages the first means, under perl: stdout, stderr and
  exit status must be the same (the file's name aside);
- each `t/refuse-*.pl` through `translate.pl`: exit 2, with the words of
  its `# refuse:` line;
- each `t/dies-*.pl` through `run.sh`: exit 255, with its `# dies:` line.

**The review of 17c** (`docs/briefs/step17c-review/`) found it gave an
empty method the value 1, and refused ordinary programs it misread;
`t/empty-method.pl`, `t/sub-through-code.pl`, `t/scanner.pl`,
`t/refuse-class-in-sub.pl`, `t/dies-undef-key.pl` and
`t/dies-new-on-instance.pl` came from it, and the first and the scanner's
`$map / 2` go red with their mending undone.

**The review of 17c's build** (`docs/briefs/step17c-build-review/`)
found it reading `$self->{n} / 2` as a pattern (`t/brace-division.pl`),
loading `List::Util` and its kin through `Sub::Util` (no longer used),
calling a class's own `isa` in its check (now `UNIVERSAL::isa`), and
`check.sh` passing a test with no words (now a failure) (D342).

**Made to fail on purpose** (2026-12-01): `ADJUST`s run from the class
up instead of the root down; the code given blessed in place instead of
wrapped; `\@_` for `[@_]`; the scalar given held by reference. Each
turned `check.sh` red (the third only once `t/copies.pl` wrote to an
element).
