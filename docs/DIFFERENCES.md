# Where Curly and Perl differ

For a reader who knows Perl: what will be different, sorted by how
much of Perl's character each difference takes, how likely it is to
be met, and where. It decides nothing. Where it and a decision
disagree, [`DECISIONS.md`](DECISIONS.md) is right and this file has a
mistake.

**Built** means the steps [`PLAN.md`](PLAN.md)'s "Where the steps stand" says are built (D331). What is decided and not built is at the end.

## How this file is kept

It is part of the process (D103), and `make test` holds it three
ways (`t/checks.py differences`):

- **Every program in "Run for this file"** is run under perl 5.42
  and under the compiler, and must do what its row says.
- **Every rated row** has a Feel, a Met and a Where from the lists
  below, and names a decision that exists; and it stands in the
  section its ratings belong to.
- **Every decision in the log is accounted for**: cited somewhere in
  this file, or listed under "Decisions that say nothing here". So a
  step that adds a decision can't finish without saying what, if
  anything, a Perl programmer will notice.

What it says perl does comes from the decisions and
[`TRAPS.md`](TRAPS.md), which `briefs/claims.py` holds to perl, and
from the programs run here.

**The ratings are a judgement**, the builder's, and are Stevan's to
move. The only evidence behind Met is the census: of 5,786 Perl
programs other people wrote to break Perl implementations, 2,633 are
refused by design, and the counts below are of those, by the first
thing each was refused for. They lean toward old Perl and toward
trick programs.

- **Feel**: what is lost. An **idiom** is something a Perl programmer
  writes on purpose and thinks of as Perl. A **habit** is ordinary
  code with nothing distinctive about it. An **accident** is what
  nobody means: a slip, or a corner of the implementation.
- **Met**: **often** (most programs), **sometimes**, **rarely**.
- **Where**: `loops`, `subs`, `printing`, `strings`, `numbers`,
  `data`, `control`, `variables`, `layout` (how a file is laid out),
  `errors`, `objects`, and `old code`, for what is met mostly when
  reading or porting Perl written before signatures and `class`.
- **†** after a decision: Curly is stricter here than it has to be.
  perl's answer could have been agreed with, and one rule with no
  exceptions was cheaper. These are the cheapest to give back.

## The shape of every difference

There is one rule (D2), and every difference follows from it:

> A program Curly accepts is a program perl 5.42 accepts, and when it
> runs without faulting it prints what perl prints, byte for byte.

So Curly never gives a Perl program a *different meaning*. Exactly
one of three things happens to a Perl program:

```
                     +--> refused        a compile error, no binary
   a Perl program ---+--> faults         stops at run time, having printed
                     |                   only the start of what perl prints
                     +--> runs           and prints what perl prints
```

**Refused**: perl accepts it and Curly won't compile it. **Fault**:
perl carries on, with a warning or a guess or in silence, and Curly
stops (`fault: MESSAGE at FILE line N.`, exit 1). A fault can't be
caught (D13).

What perl does *in silence* stays (D15): `"12" + 1` is 13, `"3 " +
1` is 4, and `$x++`, `$x += 2`, `$x .= "a"` on an undef work.

## The map

Perl's syntax and data model are whole: sigils, contexts, lists that
flatten, the operators and their precedence, statement modifiers,
`map` and `grep` and `sort`. What is reduced is terseness and
forgiveness. Curly reads as Perl under `strict`, with every warning
fatal and a severe style policy enforced by the compiler.

| | Met often | Met sometimes | Met rarely |
|---|---|---|---|
| **An idiom** | changing a list in place; `... and last`; `@_`; `eval { }`; `bless` | a count from `return @list`; calls without brackets; `local`; `9**9**9`; `sort by_name @a`; `each`; `BEGIN` | string `++`; `() = `; a block to `last` out of; the flip-flop; `redo` |
| **A habit** | `use strict; use warnings;`; `#!`; an undef printed or added | `my $a`; pushing onto the array a loop is over; catching a division by zero; an expression in a string's index; `substr` without brackets; `do { } while` | `unless ... else`; `0 <= $i < $n`; `017`; integers past 2^63 |
| **An accident** | | `say (1 + 2) * 3;`; `my $x = 10 if $c;`; `if ($x = 5)` | everything about 2^53; perl's parsing guesses; the order perl reads a row of dots in |

By where: **loops** take the heaviest loss (the first three rows of
the next section), then **subs** and **objects** for anyone coming
from older Perl, where it is a rewrite and not an adjustment. In
**printing** and **numbers** the one thing met daily is undef.
**Strings**, **data** and **control** lose spellings, not ideas.
Nearly all of the accidents are in **numbers** and in parsing, and a
careful programmer does not meet them.

## Run for this file

Each row is a whole program after `use v5.42;`. `make test` runs
every one under both.

| Program | perl 5.42 | Curly |
|---|---|---|
| `my @a = (1, 2); say for @a;` | `1` `2` | Same |
| `my @f = ("a", "b"); say unlink(@f);` | `0` | Refused |
| `say scalar gmtime(253402300800);` | `Sat Jan  1 00:00:00 10000` | Fault: `gmtime of a time outside the years 0 to 9999` |
| `package Q { sub f() { return "Q" } sub g() { return f() . __PACKAGE__ } } say Q::g();` | `QQ` | Same |
| `sub f() { return 1 } package Q { sub g() { return f() } } say Q::g();` | dies: `Undefined subroutine &Q::f` | Refused |
| `my @w = ("A", "B"); my @l = map lc, @w; say "@l";` | `a b` | Same |
| `my @a = (1, 2, 3); $_ *= 2 for @a; say "@a";` | `2 4 6` | Refused |
| `my @a = (1, 2, 3); for my $x (@a) { $x *= 2 } say "@a";` | `2 4 6` | Refused |
| `for my $i (1 .. 5) { $i == 3 and last; say $i; }` | `1` `2` | Same |
| `sub add { my ($x, $y) = @_; return $x + $y; } say add(1, 2);` | `3` | Refused |
| `sub hi($n) { return "hi $n"; } say hi "bob";` | `hi bob` | Refused |
| `sub f { return 7 } say f(1, 2, 3);` | `7` | Same |
| `sub a() { my @a = (42); return @a } my $x = a(); say $x;` | `1` | Fault: `a returned a list where one value is wanted` |
| `sub f($x) { if ($x) { return "yes"; } } say f(0);` | `0` | Fault: `f has no value` |
| `use strict; use warnings; say 1;` | `1` | Refused |
| `my $a = 1; my $b = 2; say $a + $b;` | `3` | Refused |
| `my $u; say "x: $u";` | `x: `, and warns | Fault: `undef where a string is wanted` |
| `my $x; say $x + 1;` | `1`, and warns | Fault: `undef where a number is wanted` |
| `my $n = "5 apples"; say $n + 1;` | `6`, and warns | Fault: `not a numeric string` |
| `my @q = (1, 2); for my $x (@q) { push @q, 9 if @q < 3; } say scalar(@q);` | `3` | Fault: `an array was changed while a foreach is over it` |
| `my @a = (1, 2, 3); for my $x (@a) { $a[0] = 9; say $x }` | `9` `2` `3` | Fault: `an array was changed while a foreach is over it` |
| `my @a = (1, 2, 3); my $i = 0; say "$a[$i + 1]";` | `2` | Refused |
| `my %h = (a => 1, b => 2); for my $v (values %h) { $h{new} = 1; } say scalar(%h);` | `3` | Fault: `a hash was changed while a foreach is over it` |
| `my %h = (a => 1, b => 2); for my $k (sort keys %h) { delete $h{$k}; } say scalar(%h);` | `0` | Same |
| `my %h = ("a b" => 1); say "$h{'a b'}";` | `1` | Refused |
| `if (open(my $fh, '<', 'no-such-file.txt')) { say "yes" } else { say "no: $!" }` | `no: No such file or directory` | Same |
| `open(my $fh, 'no-such-file.txt'); say "two";` | `two` | Refused |
| `open(my $fh, '<', 'no-such-file.txt') or say "no";` | `no` | Refused |
| `open(my $fh, '<', 'no-such-file.txt'); close($fh); say "closed";` | `closed` | Fault: `close of a file handle that is not open` |
| `open(my $d, '<', '.'); say "opened";` | `opened` | Fault: `open of what is not a plain file` |
| `say "[$!]";` | `[]` | Fault: `$! where no open has just failed` |
| `my %h = (a => 1); my $k = "a"; say "$h{a} $h{$k}";` | `1 1` | Same |
| `use experimental 'class'; class P { field $x :param :reader; method twice { $x * 2 } } say P->new(x => 4)->twice;` | `8` | Same |
| `use experimental 'class'; class P { field $x :param :reader; } say P->new(x => 1, x => 2)->x;` | `2` | Fault: `P->new was given x twice` |
| `use experimental 'class'; class P { field @a :reader = (1, 2, 3); } my $n = P->new->a; say $n;` | `3` | Fault: `P->a returned a list where one value is wanted` |
| `use experimental 'class'; sub helper() { return 1 } class P { method m { helper() } } say P->new->m;` | dies: `Undefined subroutine &P::helper` | Refused |
| `say ~0;` | `18446744073709551615` | Fault: `a bitwise answer of 2^63 or more` |
| `my $y = 3; say 6 & $y == 3;` | `0`, and warns | Refused |
| `srand(42); say rand(); say int(1e17);` | `0.744525000061007` `100000000000000000` | Same |
| `while (<STDIN>) { print; }` | nothing, stdin being empty | Refused |
| `my $l = <STDIN>; say defined $l ? "line" : "undef";` | `undef` | Same |
| `$ENV{CURLY_X} = 1; say $ENV{CURLY_X};` | `1` | Fault: `%ENV is read-only` |
| `my $r = {a => [1, 2]}; say "$r->{a}[1] @{$r->{a}} $r->{a}->$#*";` | `2 1 2 1` | Same |
| `my @l = (1, 2); say "count: @{[ scalar(@l) ]}";` | `count: 2` | Refused |
| `my $h = {}; say "<$h->{a}{b}>";` | `<>`, and warns | Fault: `undef where a reference is wanted` |
| `my %h = (a => 1, b => 2); @h{"a", "b"} = @h{"b", "a"}; say "$h{a}$h{b}";` | `21` | Same |
| `my $s = "abc"; say substr $s, 0, 1;` | `a` | Refused |
| `my @a = ("b", "a"); my @s = sort(@a); say "@s";` | `a b` | Same |
| `my @a = ("b", "a"); my @s = (sort (@a), 9); say "@s";` | `a b 9`, and warns | Refused |
| `my $i = 0; do { say $i; $i++; } while ($i < 2);` | `0` `1` | Same |
| `for my $k (1, 2) { do { last; } while (1); say $k; }` | (nothing) | Refused |
| `my @a = (1, 2, 3); my $r = reverse(@a); say $r;` | `321` | Refused |
| `my @a = (1, 2, 3); my $r = scalar reverse(@a); say $r;` | `321` | Same |
| `my $s = "Az"; $s++; say $s;` | `Ba` | Fault: `not a numeric string` |
| `while (1) { { last; } say "here"; last; }` | `here` | Refused |
| `say 1 < 5 < 3;` | an empty line | Refused |
| `say 010;` | `8` | Refused |
| `say 9223372036854775807 + 1;` | `9223372036854775808` | Fault: `integer overflow` |
| `say 9**9**9;` | `Inf` | Fault: `float overflow` |
| `say (1 + 2) * 3;` | `3`, and warns | Refused |
| `say 0 or 2;` | `0`, and warns | Refused |
| `my $c = 0; my $x = 10 if $c; say defined($x) ? "def" : "undef";` | `undef` | Refused |
| `say 1e15;` | `1e+15` | Fault: `a whole float this size prints two ways in perl` |
| `say 2 ** 50;` | `1.12589990684262e+15` | Fault: `a whole float this size prints two ways in perl` |
| `my $x = "1e16"; say $x + 1;` | `10000000000000001` | Fault: `two values in perl` |
| `my $x = 3; say $x . "a" . ($x = 5);` | `5a5` | Refused |
| `my @a = (1); say $a[0] + ($a[0] = 10);` | `20` | Refused |
| `say "abc" + 1;` | `1`, and warns | Fault: `not a numeric string` |
| `say substr("abc", 5);` | an empty line, and warns | Fault: `substr outside of string` |
| `say 10 / 0;` | dies | Fault: `division by zero` |
| `my $x; $x++; $x += 2; $x .= "a"; say $x;` | `3a` | Same |
| `say "3 " + 1;` | `4` | Same |
| `say 1e15 + 0;` | `1000000000000000` | Same |
| `my @a = (3, 1, 2); my ($min) = sort { $a <=> $b } @a; say $min;` | `1` | Same |
| `my @l = (1, 2); my %s = map { $_ => 1 } @l; say join(",", sort keys %s);` | `1,2` | Refused |
| `my @l = (1, 2); my %s = map { ($_ => 1) } @l; say join(",", sort keys %s);` | `1,2` | Same |
| `my %h = (1, 2, 3); say scalar(%h);` | `2`, and warns | Fault: `an odd number of values for a hash` |
| `my %h = (if => 1, q => 2); say $h{if} + $h{q}, exists $h{x} ? "x" : "no x";` | `3no x` | Same |
| `my %h = (a => 1); my @a = (0); say exists $a[0] ? "yes" : "no";` | `yes` | Refused |
| `my $h; $h->{a}{b} = 1; my @g = ([1, 2], [3]); say ref($h->{a}), $g[1][0];` | `HASH3` | Same |
| `my %h; my $x = $h{a}{b}; say exists $h{a} ? "made" : "no";` | `made` | Fault: `undef where a reference is wanted` |
| `my %h; for my $x (@{ $h{list} }) { } say exists $h{list} ? "made" : "no";` | `made` | Fault: `undef where a reference is wanted` |
| `my %h; push $h{list}->@*, 1; say scalar(@{ $h{list} });` | `1` | Same |
| `my $r = [1, 2]; say @{$r}[1];` | `2` | Refused |
| `my $r = [1, 2]; say $$r[0];` | `1` | Same |
| `my $x = 1; my $r = \$x; $r->$* += 2; ${ $r } .= "!"; say $x, ref($r), ref(\$r);` | `3!SCALARREF` | Same |
| `my $x = 1; my $r = \$x; say $$r;` | `1` | Same |
| `for ("ab") { say length == 2 ? "two" : "no"; }` | `two` | Refused |
| `my @l = map $_ => 1, "a", "b"; say "@l";` | `1 a b` | Refused |
| `my $r; say defined $r->$* ? "d" : "u";` | `u` | Fault: `undef where a reference is wanted` |
| `my $x = 1; my $r = \$x; for my $v ($x) { $r->$* = 9; say $v; }` | `9` | Refused |
| `my $p = [1]; my $q = $p; say $p == $q ? "one" : "two", [] == [] ? "one" : "two";` | `onetwo` | Same |
| `my $r = [1]; say $r + 0 > 0 ? "an address" : "no";` | `an address` | Fault: `a reference where a number is wanted` |
| `my @a = (1); my $r = \@a; say $a[0], ($r->[0] = 5);` | `55` | Refused |
| `my @rows = ([1, 2]); my @c = @rows; $c[0][0] = 9; say $rows[0][0];` | `9` | Same |
| `try { my $x = 1 / 0; } catch ($e) { say "caught"; }` | `caught` | Fault: `division by zero` |
| `sub f($n) { try { return $n * 2; } catch ($e) { return 0; } } say f(4);` | `8` | Same |
| `my $x = 1; $x or die "zero\n"; say "ok";` | `ok` | Same |
| `my ($p) = (0) or die "none\n"; say "here";` | `here` | Refused |
| `my @s; for my $i (1 .. 3) { push @s, sub { $i * 10 } } say join(",", map { $_->() } @s);` | `10,20,30` | Same |
| `my @a = (1, 2); my @s; for my $x (@a) { push @s, sub { $x } } $a[0] = 9; say $s[0]->();` | `9` | Fault: `an array was changed while a foreach is over it` |
| `my @a = (1, 2); my @s = map { sub { $_ } } @a; say defined($s[0]->()) ? "def" : "undef";` | `undef` | Refused |
| `my $n = 2; my @s; for my $i (1 .. $n) { push @s, sub { $i } } say $s[1]->();` | `2` | Same |
| `my @a = (1, 2, 3); for my $i (0 .. $#a) { push @a, 9 if $i == 0; } say scalar(@a);` | `4` | Same |
| `my $f = sub { 1 }; &$f();` | (nothing) | Refused |
| `if ("ab12" =~ /(\d+)/) { say $1; }` | `12` | Refused |
| `my ($n) = "ab12" =~ /(\d+)/; say $n;` | `12` | Same |
| `my @w = ("a bc" =~ /(\w+)/g); say scalar(@w), $w[1];` | `2bc` | Same |
| `say "\x{212A}" =~ /k/i ? 1 : 0;` | `1` | Fault: `a match without regard to case of a string with a character past ASCII` |
| `my $p = "b"; say "abc" =~ /$p/ ? 1 : 0;` | `1` | Refused |
| `my $s = "hello"; (my $t = $s) =~ tr/a-z/A-Z/; say "$s $t";` | `hello HELLO` | Same |
| `my @w = ("ab"); tr/a-z/A-Z/ for @w; say "@w";` | `AB` | Refused |
| `my ($x, $y, $z) = split /,/, "a,b,,,"; say defined $z ? "defined" : "undef";` | `defined` | Same |
| `my @f = split ".", "a.b"; say scalar(@f);` | `0` | Refused |
| `my $s = "a1b2"; $s =~ s/(\d)/<$1>/g; say $s;` | `a<1>b<2>` | Same |
| `my $n = 1234567; 1 while $n =~ s/^(\d+)(\d{3})/$1,$2/; say $n;` | `1,234,567` | Refused |
| `my $s = "ab"; $s =~ s/(a)(x)?b/[$2]/; say $s;` | `[]`, and warns | Fault: `undef where a string is wanted` |
| `my @l = ("ab"); s/a/x/ for @l; say "@l";` | `xb` | Refused |

## 1. Idioms you will miss

What a Perl programmer writes on purpose, and will reach for. This
is where the feel changes.

<!-- rows: idiom; often, sometimes -->

| Perl | Curly | Feel | Met | Where | Decision |
|---|---|---|---|---|---|
| `use List::Util qw(sum);`, `use POSIX;`, `use Exporter 'import'; our @EXPORT_OK`, `use Test;` giving `ok` unasked | None of perl's own modules, and no `Exporter`: a module is a file of the program's own, it marks what it exports, `sub ok :export (...)`, and the file that uses it lists what it takes, `use Test qw(ok is);`. An import is the file's alone: not a sub of its package, not a method of a class that calls it, not passed on to a file that uses this one; and no sub or method of the file has its name (a guess at how often: the census is single files) | idiom | often | layout, old code | D344, D347, D349, D350 |
| A loop variable or `$_` is the element itself: `$_ *= 2 for @a;`, `for my $x (@a) { $x *= 2 }`, `chomp`, `s///` or `tr/a-z/A-Z/` on one | Read-only (108 and 58 of the census's programs). `@a = map { $_ * 2 } @a;`, `@w = map { tr/a-z/A-Z/r } @w;`, or `for my $i (0 .. $n) { $a[$i] *= 2 }` | idiom | often | loops | D17, D360 |
| `last` and `next` are expressions: `my $x = ($done and last);`, `say 1 if $ok or next;` | Statements: alone, under `if` or `unless`, or after a statement and `or` or `and`: `$done and last;` is in (D260) | idiom | often | control | D62 † |
| `my ($x, $y) = @_;`, `my $self = shift;`, `$_[0]` | A sub names its arguments in a signature. With none, `sub f { ... }`, it takes any arguments and sees none (about 900 of the census's programs use `@_`) | idiom | often | subs, old code | D17, D105 |
| `eval { ... }; if ($@) { ... }` | Cut, for `try` and `catch` (step 15) | idiom | often | errors, old code | D20 |
| `bless`, `@ISA`, `our`, package variables, `AUTOLOAD`, `can` to find code | One object system, `class`; `package` only names a file's subs (453 of the census's programs; step 17) | idiom | often | objects, old code | D19 |
| A `return` is worked out in its caller's context: `return @list` is a count to `my $n = f();`; `wantarray` | A fault when a list-shaped `return` is reached by a call for one value; `wantarray` is refused. Return the count, or call it for a list | idiom | sometimes | subs | D18 |
| A sub of the program's called without brackets: `hi "bob";` | `hi("bob");` | idiom | sometimes | subs | D21 |
| `sort by_name @a`, `sort $by @a`: a sub to compare by | A block: `sort { by_name($a, $b) } @a` | idiom | sometimes | data | D89 |
| `local $x`, and the variables it is for: `$/`, `$,`, `$\`, `$"`, `$;` | Cut. An array in a string is joined with one space | idiom | sometimes | printing, old code | D17, D22 |
| `9**9**9` for "larger than anything"; `inf`, `nan` | A Num is finite: `float overflow`, `not a number` | idiom | sometimes | numbers | D37 |
| `each %h`; `while (my ($k, $v) = each %h)` | Cut: `for my $k (sort keys %h)` | idiom | sometimes | data | D22, D101 |
| A set or an index built by `map`: `my %seen = map { $_ => 1 } @list;` | Refused, for the comma in the block (perl has to guess whether the braces are a block or a hash): `map { ($_ => 1) } @list` | idiom | sometimes | data | D102 † |
| `BEGIN`, `eval STRING`, a `require` at run time, `do FILE`, `__DATA__` | Cut: the compiler sees the whole program before any of it runs | idiom | sometimes | layout | D20 |
| `my $n = chomp($s)`, `chomp(@lines)`, `chomp;` | `chomp` and `chop` are statements on one scalar variable, `chomp $line;`, or of its assignment, `chomp(my $line = <STDIN>);` (about 20 of the census's programs use the rest) | idiom | sometimes | strings | D130, D131, D219 |
| `while (<STDIN>) { chomp; ... }`, `while (<$fh>) { ... }`, `print while <STDIN>;`: each line in `$_` | Refused: `while (my $line = <$fh>) { chomp($line); ... }`, which perl tests with `defined` as it does the other; a file's handle is read by the rules stdin is | idiom | often | loops | D212, D281 |
| `while (<>) { ... }`: the files named in `@ARGV`, or stdin | Refused, and `<<>>` too; `<STDIN>` reads stdin, and `<$fh>` a file that `open` opened | idiom | sometimes | loops | D211 |
| `open(FH, $file)`, `open(my $fh, "<$file")`, `open(my $fh, '<:encoding(UTF-8)', $file)`: a bareword handle, two arguments, a layer in the mode | `open(my $fh, '<', $file)`: three arguments, in brackets, and one of `'<'`, `'>'`, `'>>'`; `use open ':std', ':encoding(UTF-8)';` says UTF-8, for every file. The name is one value: `open($fh, '<', @names)` is refused, where perl opens the array's one element | idiom | sometimes | old code | D270, D280, D285 |
| `die "bad line"` or `warn "odd"`, no newline at its end, while a file is read: perl adds `, <$fh> line 3.` | Fault, once a line has been read from a file's handle and until it is closed: perl names the handle only while it lives, which a collector cannot know. End the message in a newline, or close the file first (a guess at how often: every program that checks its input as it reads it) | idiom | sometimes | errors | D279 † |
| `binmode`, `seek`, `tell`, `$.`, `local $/;` to read a whole file, `read`, `getc` | Not in: a file is read by lines, `my @lines = <$fh>;` for all of them, and written from its start or its end | idiom | sometimes | data | D270 |
| `sprintf($fmt, @args)`, a format made as the program runs | A format is a string literal with no variable in it; pick between literals, or join | idiom | sometimes | printing | D124 |
| `~0` for all ones, `$flags & ~$mask` to clear bits: `~` of a number of 0 or more | Fault: perl's answer is an unsigned integer from 2^63 up, which Curly does not have; every bit operator's answer is a fault there (`-1 \| 0`, `1 << 63`). `$flags - ($flags & $mask)` clears the bits | idiom | sometimes | numbers | D204, D208 |
| Code in a string: `"@{[ scalar(@a) ]}"`, `"${\ join(",", @a) }"`, and anything in `"@{ ... }"` but a scalar variable and its subscripts | Refused: work the value out first, into a `my`, and put that in the string | idiom | sometimes | strings | D111 |
| `ref($self)->new`, `$obj->new`, and a class method called on an object, `$obj->make`; `my $c = $class; $c->new` | `__CLASS__->new(...)` in a method; a class method, `sub make($class, ...)`, is called on a class's name, `P->make(...)`, and calls `new` on its first parameter alone, `$class->new(...)` (a guess at how often: the census has 16 programs of `class`) | idiom | sometimes | objects | D173, D323 |
| A `my` in a class's block, shared by its methods: `class P { my $count = 0; method inc { ++$count } }` | Refused: perl runs the block where it stands, so the `my` is undef until then. A file variable above the class, or a field, says it | idiom | sometimes | objects | D171 |
| `$obj->isa("P")`, `$obj->can("m")`, `$obj->DOES(...)`, and the roles perl's `$obj->does("R")` | Refused: `$obj isa P` and `$obj does R` for the first and the last; the rest are not in the language. `does` takes a role's name as written, and an object or undef: `"C" does R` is a fault, where the roles perl looks the string up as a class's name | idiom | sometimes | objects | D19, D178, D333 |
| `$1`, `$2`, `$&` after a match: `if ($s =~ /(\d+)/) { say $1 }` | Not in: a match where a list is wanted gives its captures, `my ($n) = $s =~ /(\d+)/;` (a guess: most of the 190 census programs that wait at `=~` use `$1`). In an `s///`'s replacement they are in, the match being replaced | idiom | often | strings | D228, D352 |
| A variable in a pattern: `$s =~ /^$prefix/`, `/\Q$x\E/` | Refused: a pattern is known when the program compiles; `index` finds a string | idiom | often | strings | D229 |
| `while ($s =~ /(\w+)/g) { ... }`, `pos`, `\G`: a match that goes on from where the last left off | Refused: `/g` only where a list is wanted, `for my $w ($s =~ /(\w+)/g) { ... }` | idiom | sometimes | strings, loops | D233 |

## 2. Habits that now stop

Ordinary code, nothing clever, that perl takes and Curly doesn't.
Each is a small adjustment; together they are what the first day
feels like.

<!-- rows: habit; often, sometimes -->

| Perl | Curly | Feel | Met | Where | Decision |
|---|---|---|---|---|---|
| `use lib 'lib';`, `use FindBin;`, `require`: a program that finds its own modules | `curlyc -I lib`, as `perl -I lib`; nothing is looked for as the program runs | habit | often | layout | D344, D20 |
| `use Name;` anywhere in a file; two modules that use each other; a class or a sub named because some other file loaded it | `use` at the top, with the pragmas; a cycle refused; a file names what it uses itself, with a `use` line of its own (ratings a guess) | habit | sometimes | layout | D344 † |
| `package A; ... package B; ...` in one file; `package main;` to come back | One package line to a file, at the top; `package B { ... }` holds B's subs anywhere, and holds nothing else | habit | sometimes | layout, old code | D344 † |
| `$!` read whenever: after an `open` that worked, as a number (`$! + 0`, `$! == 2`), `$!{ENOENT}`; and anywhere: `die "no: ", $!;`, `"no: " . $!`, `if ($!)` | `$!` is a string, the system's words, and is read only while the last `open` is one that failed, else a fault (perl gives what was left there: `Inappropriate ioctl for device` after an `open` that worked). It stands in a string, `"no: $!"`, or alone on the right of `my $why = $!;`: perl reads it late, as it reads any variable, and `say $!, f();` says what `f` left | habit | sometimes | errors | D273, D284 † |
| `use strict; use warnings;`, and any pragma | Refused: `use v5.42;` is both. Then `use utf8;`, `use open ':std', ':encoding(UTF-8)';`, `no warnings 'recursion';`, `use experimental 'class';`, and nothing else (57 of the census's programs) | habit | often | layout, old code | D16 |
| A call of the program's sub from a method: `helper($x)` in a class | `main::helper($x)`: to perl a bare name in a class is the class's own sub, and the call dies (a guess at how often) | habit | sometimes | objects | D178 |
| A method, a reader or a `my method` named `floor`, `trim`, `blessed` or another of `use v5.42`'s functions, or `new`, `isa`, `END`, a class's name | Refused: perl does not install the method, or takes the name for its own (a guess at how often) | habit | sometimes | objects | D178 |
| `my $x` or a parameter `$x` in a method of a class with a field `$x`; `my $self` | Refused: perl hides the field, or the object, in silence. Choose another name | habit | sometimes | objects | D178 |
| A file with no `use v5.42;` | It is the first line, always | habit | often | layout, old code | D16 |
| `#!/usr/bin/perl` on the first line | Refused, on any line: perl reads switches from it | habit | often | layout | D33 † |
| An undef printed, interpolated or joined: the empty string, and a warning | Fault. `$x // ""` says it | habit | often | printing | D48, D15 |
| An undef in arithmetic or a comparison: 0, and a warning | Fault. (`++`, `+=`, `-=`, `.=`, `\|\|=`, `//=` on an undef are silent in perl, and work) | habit | often | numbers | D48 |
| `"5 apples" + 1` is 6, `"" + 0` is 0, `"abc" == 0` is true, each with a warning | Fault: `not a numeric string`. `"12\n"` and `" 12 "` are numbers, as in perl | habit | sometimes | numbers, strings | D40 |
| `my $a`, `my $b` | Refused: they are `sort`'s (40 of the census's programs) | habit | sometimes | variables | D55 |
| Changing an array inside a loop over it: `push @q, ...` in `for (@q)` | Fault, from the block or a sub it calls (the commonest fault in the census: 28 programs). Loop over a copy, or over `0 .. $n` | habit | sometimes | loops | D17 |
| Changing a hash inside a loop over its `values`, over itself, or over a slice or an element of it: `for my $v (values %h) { $h{new} = 1 }` | Fault. A loop over `keys %h` may change it: the keys are copies | habit | sometimes | loops, data | D17 |
| `for $x (@a)` with a variable declared outside | `for my $x (@a)` | habit | sometimes | loops | D81 |
| `try { $n / $d } catch ($e) { ... }` catches the division by zero; so with a wrong number of arguments, a method that isn't there | A fault can't be caught. Test first. `die` is caught, as in perl | habit | sometimes | errors | D13 |
| A sub that ends in an `if` or a loop returns the last thing evaluated | It has no value, and using it is a fault. End it in a `return` | habit | sometimes | subs | D18 |
| Any expression as an index in a string: `"$a[$i + 1]"`, `"$a[-$n]"` | A whole number or a scalar variable; take the index into a `my` | habit | sometimes | strings | D91 |
| Any expression as a key in a string: `"$h{'a b'}"`, `"$h{$i + 1}"`, `"$h{ a }"`; a slice there, `"@h{...}"` | A word or a scalar variable, hard against the braces: `"$h{name}"`, `"$h{$k}"`. Take the value into a `my`, or join | habit | sometimes | strings | D99 |
| A `$` or `@` in double quotes that begins no variable is text, or one of perl's own: `"cost: $ 5"`, `"@-"` | Refused: a backslash says the character (74 of the census's programs) | habit | sometimes | strings | D92 |
| `"$x::y"`, `"$x{"`, `"@a->[0]"`, `"$r->[0]->@x"`: the variable goes on | Refused; `"${x}::y"` or a backslash says what is meant. A chain through a reference goes on as in perl, `"$r->[0]{k}"` (step 13d) | habit | sometimes | strings | D92, D95, D111 |
| `substr $s, 0, 1;`, `index $s, "a";` | Brackets. `length`, `uc`, `lc`, `ord` and `chr` go without, as in perl | habit | sometimes | strings | D41 † |
| `substr($s, 0, 1) = "x";`, and assigning to any place that isn't a variable or an element | Refused: values flow, places don't; `substr($s, 0, 1, "x");` says it | habit | sometimes | strings | D17, D56, D254 |
| `my $old = substr($s, 0, 1, "x");`: the piece `substr` of four takes out | A statement on a scalar variable: take the piece with `substr` of three first | habit | sometimes | strings | D254 |
| Printing a character past ASCII with no layer: bytes, or `Wide character` | Fault, unless the file says `use open ':std', ':encoding(UTF-8)';`, in that spelling | habit | sometimes | printing | D39 |
| `map(...)`, `grep(...)` with brackets of their own; `sort (...)` with a blank | Without, or `sort(...)` hard against the word | habit | sometimes | data | D89, D262 † |
| `reverse` where one value is wanted reverses a string's characters; `sort` there is undef | Both refused there; `scalar reverse LIST` says the first. `grep` and `map` are their count, as in perl | habit | sometimes | strings, data | D84, D258 |
| `do { ... }` as a value; `last` or `next` with no label in `do { } while`; a label on it | Refused: it is no loop to perl, whose `last` leaves the loop round it | habit | sometimes | control | D58, D253 |
| Reading through what is not there makes it, in silence: `if ($seen{$x}{$y})`, `my $n = $tree->{left}{size};`, `exists $h{a}{b}` | Fault: `undef where a reference is wanted`. `if ($seen{$x} && $seen{$x}{$y})`. Storing makes it, as in perl | habit | often | data | D107 |
| The whole container through undef in a `for`, `keys`, `pop`, `shift` or a slice is made in silence, where everywhere else perl dies: `for (@{ $h{list} })`, `keys %{ $h{$k} }` | Fault: `undef where a reference is wanted`, everywhere a whole container is read. `@{ $h{list} // [] }`. `push`, `unshift`, `splice` and an assignment make it, as in perl (six of the census's programs met it) | habit | often | data, loops | D107 |
| A subscript after the braces, `@{$r}[0]`, `${$r}[0]`, `@{$h}{qw(a b)}` | Refused: the slice is `$r->@[0]`, the element `$r->[0]` | habit | sometimes | data, old code | D108 |
| A later part reads through a reference that an earlier one stores through, or a sub it calls does: `say $o->{name}, bump($o);` | Refused when a later part, or anything it calls, can store through any reference at all (a guess at how often: no program has met it yet). Take the value into a `my` first | habit | sometimes | data | D109, D114 † |
| perl's own errors, `Illegal division by zero` and the rest, are caught by `try` (or `eval`) | A fault, which nothing catches: only a `die` is caught | habit | sometimes | errors | D13, D143 |
| A message split over lines, `die "no such ",` newline `$name;` | Refused, unless the message is written to end in a newline: perl names a line of its own choosing in a statement over several lines, or in a `while`'s test | habit | sometimes | errors | D150 † |
| `q/.../`, `qq{...}` and `qw/a b/` with any delimiter, `q (x)` with a blank | A bracket hard against the word: `q(...)`, `qq[...]`, `qw<...>` | habit | sometimes | strings | D121 † |
| `$_`, `$a` or `$b` in a sub with no name: `map { sub { $_ } } @a`, which perl reads when the sub runs | Refused: take the value into a `my` first | habit | sometimes | subs, loops | D162 |
| A closure made in a loop whose list names a scalar variable: `for my $i (1 .. $n) { push @subs, sub { $i } }`, `for my $x ($r->@*) { ... sub { $x } ... }` | Refused, though for a lone range perl's own copy is exact (a guess at how often: no census program has met it yet). `my $j = $i;` in the block, and the sub taking `$j` | habit | sometimes | subs, loops | D166 † |
| A later part that calls through a reference beside an earlier part that names a variable: `my @l = ($x, $f->());` | Refused when any sub with no name in the program, or any named one with a `\&name`, may store to the variable: the compiler cannot tell which sub a reference holds (a guess at how often) | habit | sometimes | subs | D163 † |
| `&$f(...)`, `&{$f}(...)`, `&name(...)`, `&name;` | Refused: `$f->(...)`, `name(...)` | habit | sometimes | subs, old code | D21, D165 |
| `m!...!`, `m\|...\|`, `m#...#` and the other delimiters perl takes | `/.../`, or `m` and a bracket: `m{...}` | habit | sometimes | strings | D227 † |
| `unlink @files`, `unlink glob("*.tmp")`, `unlink` for `$_`: a list of names, and how many went | Refused: `unlink` takes one name. A loop (a guess at how often: scripts that clean up do it) | habit | sometimes | data | D403 |
| `stat`, `-M` and the other file tests, `chmod`, `chdir`, `glob`, `symlink` | Not in the language: refused by name. `-e -f -d -s -z -r -w -x`, `unlink`, `rename`, `mkdir`, `rmdir` and the directory calls are | habit | sometimes | data | D399 |
| `sub logit { open(my $fh, '>>', $log) or die; print $fh ...; }` called twice; a file written in a sub with no `close` and read back by the caller: a handle closes itself when it goes | Fault at the next `open` of that file, or `-s` of it: when perl closes a dropped handle is not always when it is dropped, and a file read back before then is short. `close($fh)` | habit | sometimes | data | D406, D413 |

## 3. Rare, but you meant it

Idioms and habits that few programs have. Each is a real loss to
someone.

<!-- rows: idiom, habit; rarely -->

| Perl | Curly | Feel | Met | Where | Decision |
|---|---|---|---|---|---|
| `tr#a#b#`, `y\|a\|b\|`, `tr {a}{b}`: other delimiters for `tr`, or a blank before the first | Refused: `tr/.../.../`, or each part in brackets, `tr{a-z}{A-Z}` (a guess at how often) | habit | rarely | strings | D358 |
| `1 while $n =~ s/^(\d+)(\d{3})/$1,$2/;`, the commify idiom: a constant alone, under a modifier | Refused, in words that say perl is silent of it: `while ($n =~ s/^(\d+)(\d{3})/$1,$2/) { }` (a guess at how often) | habit | rarely | strings | D361, D364 |
| `s/(\d+)/my $n = $1; $n * 2/e`, `s/x/f(); g()/e`: statements in an `/e` replacement | Refused: one expression; work the rest out before, into a `my`, or in a sub the replacement calls | habit | rarely | strings | D353 |
| `($h{$k} .= "!") =~ tr/a-z/A-Z/`, an assigning operator to an element, in brackets, before a `tr` that changes | Refused: the assignment as a statement of its own first; to a scalar variable any operator is in, `($s .= "!") =~ tr/a/b/` | habit | rarely | strings | D362 |
| `split "."`, `split "|"`, `split '\t'`, `split $sep, $s`: a string, or a variable, as `split`'s pattern | Refused for a string with any of `\ ^ $ . \| ? * + ( ) [ {` in it, which perl reads as a pattern (`split "."` gives nothing at all), and for a variable; `split ","`, `split "\t"` and awk's `' '` are in; write the pattern, `split /\./`; and after the pattern a comma, `split "," . "", $s` being one pattern to perl (a guess at how often) | habit | rarely | strings | D356, D363 |
| `tr/0-9/0-9/`, a replacement that copies the search list, to count | Refused: perl leaves its place as it is, where any other `tr` makes it a string; `tr/0-9//` counts | habit | rarely | strings | D358 |
| `use open ':std', ':encoding(UTF-8)';` in the main file alone, for the whole program | In every file of the program, above its first `use` of a module, or in none | habit | rarely | printing, layout | D345 † |
| `$_` left out before an operator, `length == 1`, `defined ? 1 : 0`, `ref eq ""`, or in empty brackets, `lc()`, `say()` | Refused: write the `$_`. Left out where the expression ends it is read, `say for @a`, `map { lc } @w` (a guess at Met) | idiom | rarely | loops | D330 † |
| A dereference without braces and a blank before its subscript, `@$r [0]`, or through a scalar a reference holds, `@$$r`, `$$$r`, `$$r->[0]` | Refused: hard against, `@$r[0]`; through the scalar, a `my` first | habit | rarely | data, old code | D330 |
| A reader of an array or a hash field where one value is wanted: `my $n = $p->items;` | Fault: `P->items returned a list where one value is wanted`; `my @l = $p->items; my $n = scalar(@l);` | habit | rarely | objects | D18, D172 |
| A method call whose method in some class returns a list, where one value is wanted | Fault where the method reached is list-shaped, whichever class it is; a call's arguments are built as one list if any method of a name among them may give one | idiom | rarely | objects | D172 |
| `$o->m (1)`, a blank before a method's bracket; `: param`, `:param( x)` | Refused: hard against the name, and hard against the colon and brackets (a guess at how often) | habit | rarely | objects, layout | D178 |
| A file open twice at once, one handle to write it: a log read back while it is written | Fault at the second `open`: perl holds back what is written, and what the other handle then sees depends on how much. Close the first | habit | rarely | data | D276 |
| `open(my $d, '<', $dir)` of a directory, `open(my $n, '>', '/dev/null')`, a pipe's name | Fault: only plain files open | habit | rarely | data | D275 |
| `close($fh)` twice, `close` after an `open` that failed, `eof` of a closed handle: false or true, in silence | Fault; and what perl warns of, a read or a write of a closed handle or the wrong way, is one too | habit | rarely | errors | D277 † |
| `open($h{log}, '>', $f)`, `<$h{log}>`, `close $h{log};`: a handle made or read in an element | `open(my $fh, ...)` and then store it; `my $fh = $h{log};` and then `<$fh>`; `close($h{log})` with its brackets | habit | rarely | data | D271, D281, D283 |
| String increment: `"aa"++` is `"ab"`, `"Az"++` is `"Ba"` | Fault. A numeric string that is stepped becomes a number | idiom | rarely | strings | D52 |
| A list assignment has a value, its right side's count: `my $n = () = f();`, `if ((my @r = f()))` | A statement, and refused as a value | idiom | rarely | data | D78 |
| `$ENV{TZ} = "UTC";`, `delete $ENV{X}`: a change to the environment, for a child process | `%ENV` is read-only: a change is a fault (a guess: there are no child processes yet) | habit | rarely | data | D216 |
| `eof()` for the end of `<>`'s files, `eof` alone for the handle read last | `eof(STDIN)` | habit | rarely | loops | D214 |
| `$0`, the program's own name | Refused: the compiled program's path is not perl's | habit | rarely | printing | D211 |
| `printf(STDERR "%s\n", $x)`, a handle inside the brackets | `printf STDERR "%s\n", $x;` | habit | rarely | printing | D218 † |
| A bare block is a loop that runs once: `{ ...; last if $x; ... }` | A scope and nothing else; an unlabelled `last` nearest one is refused. Label the loop that is meant | idiom | rarely | control | D59 † |
| `for my $i (0 .. $#a, 9) { ... push @a, ... }`, `for my $i (reverse 0 .. $#a)`: a range that is not the whole list | The freeze's fault: a loop over one range alone freezes nothing (D259) | habit | rarely | loops | D81, D259 |
| `int` or `abs` of an answer from 2^63 to 2^64: `int(1e19)`, `abs(-2**63)` | Fault: perl's integer there is unsigned | idiom | rarely | numbers | D201 |
| `-f -r $x`, a stacked file test; `-e _`, the file asked of last | Refused: `-r $x && -f $x` | idiom | rarely | data | D400 |
| `-e $fh`, `-s $fh`: a file test of a handle | Fault: a test takes a name | habit | rarely | data | D401 |
| `opendir(DIR, $d)`, a bareword directory handle (which `use v5.42` refuses too) | `opendir(my $dh, $d)` | habit | rarely | data | D404 |
| `sleep;` for ever; `sleep(-1)`, which warns and gives 0 | Refused; a fault | idiom | rarely | control | D409 |
| `times`, `use integer` | Cut; `gmtime`, `localtime` and `sleep` are in, the last of step 22 | habit | rarely | numbers | D200, D411, D412 |
| The flip-flop, `..` where one value is wanted; a range of strings, `"a" .. "e"` | Refused; a string as the end of a range is a fault | idiom | rarely | control, data | D80 |
| `redo`, `goto`, `continue` blocks | Cut | idiom | rarely | control | D62 |
| `last` or `next` in a called sub, a sub with no name, or a `map`, `grep` or `sort` block, leaves the loop round it | Refused | habit | rarely | control | D87, D165 |
| `unless (...) { } else { }` | Refused: it is an `if` written backwards | habit | rarely | control | D54 † |
| Chained comparisons: `0 <= $i < $n` (since 5.32) | Refused; `0 <= $i && $i < $n`. A later step can take them | habit | rarely | control | D50 † |
| A label in any case, on any statement | On a loop, in capitals, checked as the program compiles | habit | rarely | control | D61 † |
| `foreach (my $i = 0; $i < 3; $i++)`: the two words are one | `for` has three parts; `foreach` is over a list | habit | rarely | loops | D81 † |
| `for my $i (1 .. $n) { $n-- }`: perl fixes a range's ends as the loop starts | Refused: a loop may not change a scalar its list names | habit | rarely | loops | D77, D81 † |
| A reference to an element, `\$a[0]`, `\$h{k}`; `\` before a list or a slice; a reference to a loop's variable or to `$_`, `map { \$_ } @a` | Refused (11 of the census's programs that waited for step 13c take one of these) | idiom | rarely | data | D17, D110 |
| Going on through a reference that a scalar holds: `$r->$*->[0]`, `${ $r }->{k}` | Refused, though perl takes it: `my $s = $r->$*; $s->[0]` (a builder's default at step 13c, stricter than it has to be) | habit | rarely | data | D108 |
| In a string, a subscript after the braces or a postfix form: `"${$s}->[0]"`, `"@{$r}[1]"` (a subscript to perl), `"$r->@*[0]"` (text to perl) | Refused: `"$r->[1]"`, or a backslash, `"$r->@*\[0]"` | habit | rarely | strings | D114 |
| A hash's slice through a reference in a string, `"$r->@{'a', 'b'}"` | Refused, as `"@h{...}"` is: join it | habit | rarely | strings | D99, D111 |
| A loop over a scalar through a reference, or over a scalar whose reference is taken, whose block stores to a scalar under another name: `for my $v ($$r) { $x = 9 }` | Refused: perl's loop walks the scalar itself, and a store under any name shows in the loop's variable | habit | rarely | loops, data | D109, D77 |
| A reference printed, joined, used as a hash's key or compared with `<`: `say $r;`, `$seen{$r}++` | Fault: `a reference where a string is wanted`, `... a number ...`. `==` and `!=` between two references say whether they are one container | habit | rarely | printing, data | D112 |
| `$#a = -2` empties an array; `$#a += 1`, `$#a++`, `($#a = 0)` as a value | A fault below -1; the rest refused: `$#a = N;` is a statement | habit | rarely | data | D251 |
| `%h{...}`, the slice of keys and values | Not in, and not proposed. `@h{...}` and `@a[...]` are in, on the left of `=` too | idiom | rarely | data | D100, D104 |
| A slice among other targets, `($x, @h{"a", "b"}) = ...`; `@a[0, 1] += 1` | A slice is the one target of its assignment, with `=` | habit | rarely | data | D100 |
| `exists $a[0]`, `delete $a[0]`, `keys @a`: the hash builtins on an array | For a hash alone | habit | rarely | data | D104 |
| `caller` | Cut: a sub can't see how it was called | idiom | rarely | subs | D18 |
| `DESTROY` at a known moment; `weaken` | No reference counts: a cycle is just collected | idiom | rarely | objects | D26 |
| Formats, `tie`, `reset`, `study`, `$[`, one-argument `select` | Gone for good | idiom | rarely | old code | D22 |
| `${name}` outside a string; a name past ASCII | `$name`, ASCII | habit | rarely | variables | D55 |
| `017` is octal | Refused: `0o17` | habit | rarely | numbers | D38 |
| An integer past 2^63 - 1 becomes unsigned, then a float, in silence | Fault: `integer overflow` (12 of the census's programs) | habit | rarely | numbers | D23 |
| No limit on recursion | `recursion too deep`, about 3,800 calls for a small sub today. The number is the implementation's | habit | rarely | subs | D68 |
| The file's last statement needs no semicolon | It does; the last of a block doesn't | habit | rarely | layout | D75 † |
| `use open qw(:std :encoding(UTF-8));`, `':utf8'` | The one spelling | habit | rarely | layout | D39 † |
| `try { ... } catch ($e) { ... } finally { ... }`; `defer { ... }` | Not in: `finally` is experimental in 5.42 and `defer` needs `use feature` | idiom | rarely | errors | D144, D221 |
| A sub that ends in a `try`, worth its last statement's value | A fault where its value is used, as for a sub that ends in an `if` | idiom | rarely | errors, subs | D143, D18 |
| Two heredocs on a line, `<< "END"`, `<<""`, a terminator with a blank in it | One heredoc on a line, its terminator a word hard against `<<` | habit | rarely | strings | D123 † |
| `%i`, `%ld`, `%F`, `%2$s`, `%v`, `%n` in a format; a flag perl ignores | `%d`, `%f`; no argument by its number | habit | rarely | printing | D125 |
| `sprintf("%s-%s", "a")`: a missing value printed as nothing, a value too many dropped | A fault, both ways | habit | rarely | printing | D126 |
| `state $n = 0;`, `my sub f { }` | Not built yet: a closure over a `my` says the first, a sub with no name in a `my` the second | idiom | rarely | subs | D160 |
| `x{,3}`, `x{ 2 }`, a brace in a pattern that is no quantifier's | Refused: `x{0,3}`, `x{2}`, `\{` | habit | rarely | strings | D236 |
| `my Dog $spot;`, `my Dog $spot = $anything;`, `my Dog ($a, $b);`, `my Dog @pack = @anything;`: perl's own typed lexical, which holds the variable to nothing | It is a type here: refused with no value (`my Maybe[Dog] $spot;` holds undef), a fault when what it is given is no `Dog`, the list written `my (Dog $a, Dog $b)`, and each element stored in `@pack` held to be a `Dog` (a guess at how often: no census program has one) | habit | rarely | objects, variables | D365, D368, D369, D374 |
| A class, a role or a package named `Int`, `Num`, `Str`, `Bool`, `Any`, `Maybe`, `ArrayRef`, `HashRef` or `CodeRef` | Refused: each is a type's name (a guess: `Str` and `Maybe` are the likely ones) | habit | rarely | objects | D366 |

## 4. Accidents

What nobody means: slips perl lets by, and corners of perl's
implementation. Most of the decision log is about these, and almost
none of a working day is. A programmer who keeps perl's warnings
quiet has met few of them.

<!-- rows: accident; often, sometimes, rarely -->

| Perl | Curly | Feel | Met | Where | Decision |
|---|---|---|---|---|---|
| `tr/$x/y/`, `tr/a/@/`: a `$` or `@` in a `tr` list, which perl takes for the character and a reader for a variable | Refused: `\$`, `\@` | accident | rarely | strings | D358 |
| `tr/a-z/XY/c`, `tr/a-z/_/cd`, `tr/\xe9/\x{100}/`, `tr/a-c-e//`, `tr/a/xyz/`, `tr/\U...//` | Refused: perl maps by places among the characters the list does not hold, answers by how it holds the string, dies, or warns | accident | rarely | strings | D358 |
| `my $n = split /(,)/, $s;`, `if (split /(a)?./, $s)`: the count of a split whose pattern captures | Refused, and from a sub to a caller that wants one value a fault: perl's count takes a group a quantifier gave back for one that holds something, 2 for a list of one | accident | rarely | strings | D359 |
| `split /,/, $s, "2"`, `split /,/, $s, 1 - 1`, a limit of `2.5` in a variable | A limit of constants not written as a number is refused, and one that is not an Int a fault: perl takes each for a number in silence, and folds `1 - 1` to the 0 that gives a split assigned to a list a limit of its own | accident | rarely | strings | D357 |
| `$s !~ tr/a/b/`; `$s =~ tr/a/b/r;` or a count alone as a statement | Refused: perl makes the change and turns its count round; a value nothing takes is refused, as any is | accident | rarely | strings | D355 |
| `$s !~ s/a/b/`; `$s =~ s/a/b/r;` alone as a statement | Refused: perl makes the change and turns its count round, or with `/r` does not compile it; a new string nothing takes is refused | accident | rarely | strings | D355 |
| `s/(a)(x)?/[$2]/`, a group that took no part, read in a replacement | Fault: `undef where a string is wanted`, where perl puts nothing there and warns | accident | rarely | strings | D352 |
| `s/(a)/[$1[0]]/`, `s/(a)/$0/`, `s/(a)/\1/`, `s/(a)/$2/`: a subscript after a group, perl's program name, a backslash and a digit, a group the pattern lacks | Refused: perl reads an element of its `@1`, the program's name, `$1` with a warning, and undef with one | accident | rarely | strings | D352 |
| `s/(\w)/ join("", split(m{,}, $1)) /e`, a `split` or a `tr` in an `/e` replacement; `s/x/'\/'/e`, a backslash before the delimiter in one | Refused, though perl runs a `split` and a `tr` there without touching `$1`, and takes the backslash away before it reads the code (the build's own narrowing, Stevan's to undo) | accident | rarely | strings | D353, D364 |
| A `Name.pmc` beside `Name.pm`; a directory `5.42.0` or `x86_64-linux` under `-I`; a file of the program's called `open.pm` or `Strict.pm` there; `-I ./lib`, `-I lib/` | Each refused: perl would load another file than the one meant, or spell its name another way in a message | accident | rarely | layout | D346 |
| A sub `Point` in package `Geo` beside a class `Geo::Point` or a class `Point` (perl calls the sub for the class's name); `__PACKAGE__->new`; `Name->f` of a package; a sub named `import` | Each refused | accident | rarely | layout, objects | D346 |
| `__PACKAGE__` at the top of a module that has no package line (perl gives the package of whichever file loaded it first); a role of another file that reads its file's `my` variable, done by a class after other fields (the roles perl loses the variable) | Each refused | accident | rarely | layout, objects | D348 |
| `map $_ => 1, @a`: the fat comma ends `map`'s expression, so the list is `(1, @a)` and each maps to itself; `print $$s "a"`, `$$s` taken for a file handle | Refused: `map { ($_ => 1) } @a`; `print {$$s} "a"` for the handle, `$s->$*` for its value | accident | rarely | data, printing | D330, D85 |
| `P->new(x => 1, x => 2)`; `P->new("x")`; a name that is no parameter; a required one missing | Each a fault, found before any of the construction runs: perl lets the last win in silence, warns of the odd count, and dies of the others only after the defaults and `ADJUST` blocks have run | accident | rarely | objects | D178, D187 |
| An object printed or made a hash's key: `say $obj;`, `$seen{$obj} = 1` | Fault: `a reference where a string is wanted`, where perl uses its address | accident | sometimes | objects | D176 |
| `$self = ...` in a method | Refused: `$self` is read-only | accident | rarely | objects | D175 |
| `print $fh (1 + 2) * 3;` prints 9 to the file; `print $fh \@a;` warns; `print($fh "a")` | After a handle the list has no brackets of its own, and `\` is refused; `print { $fh } ...` takes anything | accident | rarely | printing | D278 |
| `say (1 + 2) * 3;` prints 3 | A builtin's brackets and then an operator: refused. `say +(1 + 2) * 3;` is perl's own way round | accident | sometimes | printing | D21 |
| `my $x = 10 if $c;` leaves in `$x` what it last held | `my` under a modifier, or in an operand that may not be worked out: refused | accident | sometimes | variables | D56 |
| `if ($x = 5)`: perl warns that `==` was meant | Refused, wherever a `=` with a constant on its right is tested for truth | accident | sometimes | control | D53 |
| A second `my` of a name in one scope; a statement that only has a value; `$x = 1 and $y = 2;` | Each refused. A value alone is a sub's last statement | accident | sometimes | variables | D56 |
| `*=`, `/=`, `**=`, `%=`, `x=` on an undef: a warning | Fault | accident | sometimes | numbers | D56 |
| `say 0 or 2;` is `(say 0) or 2`; `not (0) \|\| 1` is `(not 0) \|\| 1` | A word operator after `say`'s argument or bare among arguments, a tighter operator after `not (...)`: refused | accident | rarely | printing | D51 |
| `say $x -1;` takes `$x` for a file handle; `warn $x -1;`, `join $x -1, ...` do not compile, for the same guess | Refused | accident | rarely | printing | D56, D286 |
| `print $fh next_line(), "\n";` where the sub, or the list itself, assigns `$fh` (or changes the array, hash or reference the handle was taken from); `open($fh, '<', pick())` where `pick` assigns `$fh` | Refused: perl has taken the handle before the list or the name is worked out, and writes to, or opens, one that nothing holds (`print() on unopened filehandle`). Take the handle, or the name, into a `my` first | accident | rarely | data | D287 |
| `undef * 2` is undef of a glob named `2`, in silence | Bare `undef` only where perl can't take what follows for its argument; else `(undef)` | accident | rarely | variables | D48 |
| A sub named for a word of perl's is never called: after `sub q($x) {...}`, `q(5)` is the string `5` | A sub may have no name perl gives a meaning to (266 words) | accident | rarely | subs | D21 |
| `-a(2)` is `-(a(2))`, where `-e(2)` is a file test: by the letter | A file test for the eight letters that are, as in perl; a minus hard against any other one letter: refused | accident | rarely | subs | D73, D400 |
| `-s($f) + 1` is the size of the file `$f + 1`; `-s("a", "b")` is of `b` | Refused: a file test's brackets do not end its operand. `(-s $f) + 1` | accident | rarely | data | D400 |
| `-s $f` while `$f`'s file is open for writing is short by what perl has not written yet, 0 for a small file; so is `-z` | Fault: `close` first. The same of the file stdout goes to | accident | rarely | data | D402 |
| `-e $line` with the newline still on it: false, and warns | Fault, when the test fails | accident | rarely | data | D401 |
| `mkdir($d, "0755")` makes mode 1363 octal less the umask: the string is read as decimal | Fault: the mode is a whole number, `0o755` | accident | rarely | data | D403 |
| `floor(1e15)` prints `1e+15`: perl's `floor` and `ceil` give floats | A whole number below 10^15; from there the float, a fault when printed | accident | rarely | numbers | D410 |
| `gmtime` and `localtime` of a time before the year 0 or after 9999 | Fault | accident | rarely | numbers | D407 |
| `$x & $y == 3` is `$x & ($y == 3)`, and perl warns of a precedence problem | A numeric comparison without brackets as an operand of `&`, `\|` or `^`: refused, `6 & 3 == 3` too, where perl folds and is silent | accident | sometimes | numbers | D208 † |
| `hex(" ff")`, `oct("755 ")`, `oct("7z")`: perl warns, or stops reading in silence; `hex("100000000")` warns it is not portable | Fault: `hex` and `oct` take what perl takes in silence and whole, up to 32 bits | accident | rarely | numbers | D203 † |
| `srand(-1)` is `srand(1)`, `srand(1.5)` is `srand(1)`, `srand("1e3")` overflows: perl reads the seed as a string | Fault: an Int of 0 or more, a whole float below 10^15, or digits alone | accident | rarely | numbers | D205 † |
| `sqrt(-1)` and `log(0)` die, and `try` catches them; a negative zero to `atan2` is pi or 0 by its past | Faults, which nothing catches | accident | rarely | numbers | D202 |
| `rand * 2` is `rand(*2)`, `rand < 1` a glob; `say $x ~5` takes `$x` for a file handle | Refused: `rand()` before any other operator; a blank after the `~` | accident | rarely | numbers | D207 |
| `exit $x \|\| 1` is `(exit $x) \|\| 1`, and perl warns | An operator after `exit`'s argument that binds more loosely than a named unary operator: refused | accident | rarely | control | D217 |
| `my @ARGV`, `my %ENV` hide the arguments and the environment, in silence | Refused | accident | rarely | variables | D215 |
| `if (my $line = <STDIN>) { ... }` with no `else`, `print ... if $l = <STDIN>;`, `($l = <STDIN>) \|\| ...`: perl runs each and warns that the line can be `"0"` | Refused, and before `//` too; with an `else`, in an `elsif`, and in `while (my $line = <STDIN>)` it is in (a guess: sometimes) | accident | sometimes | loops | D222 |
| `while (1 && ($l = <STDIN>))`, `$h{<STDIN>} = 1 ? <STDIN> : 2`: perl folds the constant away, and tests the line with `defined`, or works the element out first | A line read beside a constant test is refused | accident | rarely | loops | D222 † |
| `$h{<STDIN>} = <STDIN>` reads the key's line first, against the order of every other assignment | Refused when working out the element reads a line or calls a sub | accident | rarely | data | D213 † |
| A line with a malformed or cut UTF-8 character under `use open`: perl warns, or drops a cut one in silence | Fault: `malformed UTF-8 read` | accident | rarely | strings | D211 |
| `!$x == $y` is `(!$x) == $y`, and 5.42 warns | Refused | accident | rarely | control | D50 |
| `"ab" x3`; `length - 5`; `$x =- $y`; `65.66.67`, which is `ABC` | Each refused | accident | rarely | strings, numbers | D44, D41, D56, D38 |
| `{ }` alone is an anonymous hash; `while ()` loops for ever | Each refused | accident | rarely | control | D56, D62 |
| Whether `{` is a block or a hash is perl's guess: `{ $x => 1 }` as a sub's last statement is a block, `{ "$x" => 1 }` a hash; `say { ... }` is a file handle | Where a value may begin `{` is a hash; where a statement may, a block, and the shapes perl guesses at are refused: `+{ ... }` says a hash | accident | rarely | data | D113 |
| A store through a loop variable or `$_` that holds undef makes an array in the list itself; `($c ? $r : $s)->[0] = 5` makes `$r`, where `f()->[0] = 5` dies | Fault: only a variable or an element is made, and not a read-only one | accident | rarely | data, loops | D114 |
| `my $x = (4, 5, 6);`: the comma operator, and a warning | Refused: no comma operator, but in a `for`'s first and third parts | accident | rarely | variables | D60 |
| A word before `=>` is quoted across a line end, but `true` and `v65` are not | A word is a string before `=>`, or alone in braces, only on one line with them | accident | rarely | data | D102 † |
| `-bar => 1` and `$h{-bar}` are the string `-bar` | Refused: write `"-bar"` | accident | rarely | data | D102 |
| A closure over a `foreach`'s variable sees a later store to the array: `for my $x (@a) { push @s, sub { $x } } $a[0] = 9;` | The closure has a copy, and the array is frozen for good: the store is the fault `an array was changed while a foreach is over it` (a guess at how often) | accident | rarely | loops, subs | D162 |
| A list with an odd number of values assigned to a hash warns, and the last key has no value; an undef as a key warns, and is the empty string | Each a fault | accident | rarely | data | D15, D48 |
| `$h {a}`, a blank before the brace; `exists $h{k};` or `keys %h;` alone as a statement, in silence | Each refused | accident | rarely | data | D104 † |
| `exists $h{a} + 1` dies as it runs; `keys %h + 1` does not compile | Refused, with the brackets that say what was meant: `exists($h{a}) + 1` | accident | rarely | data | D102 |
| A row of dots is one operation that reads each piece late: `$x . "a" . ($x = 5)` is `5a5` | Refused when a later piece, or a sub it calls, changes a variable an earlier piece reads. It refuses `$x . ++$x` too, which is `44` either way | accident | rarely | strings | D57, D69, D74 † |
| `$a[$i++] = $i . "v";` joins the string after the index is worked out, and stores `1v` | Refused when the index or key of an element changes a variable that a concatenation on the right reads | accident | rarely | data, strings | D57, D104 |
| `$t .= ($u = $x . $z);` never assigns `$u`, in 5.42 | Refused. A fault of perl's, not a rule of it | accident | rarely | strings | D57 |
| A list is the containers themselves: `$a[0] + ($a[0] = 10)` is 20; `my @b = ($x, bump());` has the `$x` that `bump` left | Refused when a later part can change what an earlier part names (81 of the census's programs, which hunt for this) | accident | rarely | data | D76 |
| `method m { }`, empty and with no signature, gives back the object where a list is wanted | Fault there (found by the fuzzer) | accident | rarely | objects | D321 |
| `[$x, ($x = 5)]` and `{a => $x, b => f()}` copy their items when the last is worked out, so `$x` is the 5, or what `f` left | Refused when a later item can change what an earlier one names, as for a list (found by the fuzzer) | accident | rarely | data | D320 |
| A match or a readline among a call's arguments makes them one list, so in `f($x, ($x = 5), "ab" =~ /(a)(b)/)` the `$x` is the 5; as a list slice's one index it is a list too, `(5,6,7)["2 0" =~ /(\d)/g]` is 5 | Refused: a later argument that can change an earlier scalar, and such a slice where one value is wanted (found by the review of 2026-11-29; reading the scalar late is to come) | accident | rarely | subs | D322 |
| `for my $x ($p, $q)` walks the variables themselves | Copies; refused when the block can change one | accident | rarely | loops | D77 |
| A `map` in a loop's list gives copies | Its arrays are frozen all the same | accident | rarely | loops | D88 † |
| An element or a slice past the end, in a `foreach`'s list or a call's arguments, is quietly made | Fault | accident | rarely | loops, subs | D80 |
| `substr` past the end is undef, `"a" x -1` is empty, each with a warning | Fault | accident | rarely | strings | D41, D44 |
| `"\q"`, `"\x4 "`, an octal escape cut short by an `8`: a warning, or a NUL in silence | Refused | accident | rarely | strings | D43 |
| A "character" is any number below 2^63, a surrogate too; printing a noncharacter warns | `chr` of anything but a Unicode scalar value: `not a character`. Printing a noncharacter: fault | accident | rarely | strings | D42 |
| `@a[0]`, a slice of one; `defined(@a)`; `my ($x, $x)`; an array among the targets that isn't last | Each refused | accident | rarely | data | D80 |
| A store before the start of an array dies | Fault | accident | rarely | data | D80 |
| `@a = sort { ... } @a` sorts in place and drops elements that were never stored | An undef there is a fault | accident | rarely | data | D87 |
| A `sort` block's value past 32 bits wraps | Fault | accident | rarely | data | D89 |
| `$c ? (LIST) x 1 : ...`, which perl 5.42 compiles wrongly and answers with garbage | Refused there, and a count perl folds to 1 (found by the fuzzer) | accident | rarely | data | D247 |
| An index that frees the container it indexes: `$v->{f()}` where `f` assigns `$v`, which perl reads as undef or dies of | Refused when an index or key can change what holds its container (found by the fuzzer) | accident | rarely | data | D246 |
| `[$x, f()]` and `{ k => $x, j => f() }` where `f` changes `$x`: perl copies the items when the container is made, after the call | Refused, as in a list (found by the review of classes) | accident | rarely | data | D302 |
| `two(substr($s, 0, 2), f())` where `f` changes `$s`: among a call's arguments, in a loop's list and in `sprintf`'s, `substr` is the piece of the string itself to perl, read late | Refused there, and in any list (a guess: nobody writes it on purpose) | accident | rarely | strings | D303 |
| `$h{{ ... }->{k}}`, `sort(({ ... }->{k}), ...)`: a brace first in a key, or in the brackets after `sort` or `say`, which perl guesses at and mostly does not compile | Refused, unless a word or a string and a comma begin it, as perl guesses; `+{ ... }` says it | accident | rarely | data | D304 |
| `method hook { }`, empty and with no signature, called for a list: perl gives the object and the arguments back | Fault there; for nothing or for one value it runs | accident | rarely | objects | D301 |
| A `my method` that calls itself (perl dies: it does not see it in its own body); a method named `_` or `SIG` (perl keeps the names in `main`, and the call dies); `sub A::f` | Each refused | accident | rarely | objects | D300 |
| A sub called for nothing works its value out for nothing: a range it gives back is a flip-flop, `(LIST) x N` and `reverse` work on one value, a match under `/g` matches once and moves `pos`, a `sort` is skipped | The sort skipped too; the others a fault as the sub gives them back (found by the fuzzer) | accident | rarely | subs | D245, D291 |
| `0x1_0000_0000` warns non-portable; `1.` is a number; digits past 2^63 - 1 are a float in silence | Each refused | accident | rarely | numbers | D38 |
| A whole float from 10^15 up to 2^53 prints as `1e+15` or as `1000000000000000`, by what was done with it before | Fault when it is made a string; `+ 0` makes the Int, in both. So `say 1e15;` and `say 2 ** 50;` fault | accident | rarely | numbers | D36 |
| `"1e16" + 1` is `10000000000000001` or `1e+16`, by the string's past; `"3.0"` is added as a float or as an integer, by its past | Fault where the two answers part. A string is a number by how it is written | accident | rarely | numbers | D40 |
| An Int of 2^53 or more that is exactly a double, beside a whole float or a string: two answers, by the Int's past | Fault | accident | rarely | numbers | D45 |
| `++` on a float past 2^53 warns `Lost precision`; `"009"++` is `"010"` or 10 | Fault | accident | rarely | numbers | D52 |
| `"Inf"`, `"NaN"` and `"0 but true"` are numbers, in silence | Fault | accident | rarely | numbers | D40 |
| `substr("abc", 0, 1e30)` is `ab`: the machine's own cut of a float | Where a whole number is wanted it is cut toward zero and must then be an Int | accident | rarely | strings | D41 |
| `die("a") . "b"`, `if (die ...)`, `say 1 if die ...;`: perl warns of a precedence problem, and dies with `a` | Refused: a `die` is never tested or a left operand | accident | rarely | errors | D146 † |
| `# line 100 "other.pl"`, a comment that changes the line and the file a `die` names | Refused | accident | rarely | layout | D147 |
| After a string read as a number underflows (`"1e-310" + 0`), an uncaught `die` exits 34, perl's `$!`, not 255 | A fault at the `die` | accident | rarely | errors | D151 |
| `sprintf("%d", 1e30)` is `-1`; `%g` of `-$x` is `-0` or `0` by what `$x` was; `%3c` pads a wide character by its bytes | A fault where perl's conversion is the machine's or has two answers; `%c` takes no width | accident | rarely | printing | D127, D131 |
| `qq[$x\[0\]]` is an element of `@x`: the backslash before the bracket goes before the variables are read | A backslash before a `qq`'s own bracket is refused | accident | rarely | strings | D131 |
| `uc` of a U+0345 before a combining mark moves the U+0399 past the marks, and makes one of two | Fault; every other character by perl's own tables | accident | rarely | strings | D257 |
| `my ($n) = f() or die "...";`, `$x = f() or die "..." if $y;`: a list assignment before `or die`, a modifier after it | Refused: perl tests the list assignment's count (T670); the modifier is over the whole | accident | rarely | errors | D260, D274, D290 |
| `"\Uab\Lcd\E"`, `"\Ua\Qb\E"`, `"\Uh\lello"`, `"x\E"`, `"\F..."`: case escapes in each other, or past a run's start | Refused: a run of `\U`, `\L` or `\Q` ends at `\E`, and none is inside another | accident | rarely | strings | D256 |
| `undef @a[0, 1]` makes only the last element undef; `my $y = undef $x;` | Refused: `undef $x;` is a statement | accident | rarely | variables | D252 |
| `scalar @a + 1` is `scalar(@a + 1)` | Refused: `scalar(@a) + 1` | accident | rarely | data | D250 † |
| `scalar reverse(@e)` of an empty array reverses `$_` | Fault | accident | rarely | strings | D258 |
| A line `=pod` in the middle of a statement; a `# line` comment inside POD | Refused | accident | rarely | layout | D255 |
| `do { } while (die "x\n")` runs for ever | Refused: a `die` in that test | accident | rarely | control | D253 |
| `die join(" ", @l)` over two lines, its last item ending in a newline | Refused: only a literal, a concatenation's last piece or a `sprintf`'s format is looked at | accident | rarely | errors | D261 |
| `/i` folds past ASCII: `"\x{212A}" =~ /k/i` matches, and `"\xdf" =~ /ss/i` | A match under `/i` of a string with a character past ASCII is a fault, as `uc` and `lc` past ASCII are | accident | sometimes | strings | D230 |
| A group that captures inside a repeated group, `/(?:(a)\|b)*/`: perl keeps or forgets its value by rules of its own | Refused, unless it is the repeated group itself: `(a\|b)*` | accident | rarely | strings | D231 † |
| A pattern with a backreference that backtracks without end, `/^(c?)(?:a\|aa)*\1c$/`, or fails after a repeat on a run of some thousands of characters, `/(y?)x+\1z/`: perl's shortcuts often finish the first at once | A fault past the limit on the matcher's steps, which grows with the pattern and the string. A pattern with no backreference is matched in time in proportion to the two, as perl is quick at and sometimes where it is not (the rating is a guess) | accident | rarely | strings | D232, D240, D244 |
| `$s =~ /a/ ** 2`, and `$s !~ /a/ =~ /1/`: perl matches `$_` in the first, and warns of the second | Refused: bracket the match | accident | rarely | strings | D239 |
| `/b+&(?:a{2}){2}/`, a count of a string inside a group repeated at least twice: perl 5.42 says no to strings it matches, a bug of its own; and a lazy quantifier with a character past U+00FF, where its answer goes by how it keeps the string | Refused, both: `(?:aa){2}` says the first | accident | rarely | strings | D239 |
| `[aeiou.]`, a class with `:`, `=` or `.` and three letters in a row, or one of the three twice: perl warns of some, by likeness to `[:alpha:]` | Refused: write `\.` | accident | rarely | strings | D239 |
| `!$x =~ /a/` is `(!$x) =~ /a/`; `@a =~ /x/` matches the count | Refused | accident | rarely | strings | D234 |
| A class named `ARRAY`, `HASH`, `CODE`, `OBJECT`, `REF` or another name perl gives as a reftype | Refused: perl's `isa` is true of such a name for every instance of that reftype, and `ref` of the object is that name (a guess at how often: rarely, and by accident) | accident | rarely | objects | D341 |

The thread through the last six rows: **in perl a value remembers
what was done with it, and in Curly a value has no past.** `my $x =
1e15; say $x;` prints `1e+15`; after `my $y = $x + 1;`, the same `say
$x` prints `1000000000000000`. Wherever perl has two answers by a
value's past, Curly faults.

## Where the outcome itself is not perl's

The only places a program that Curly runs to its end can be told from
the same program under perl. None is on stdout but hash order.

- **stderr is Curly's own** (D12): a fault's text needn't match
  perl's. Only stdout and the exit status are promised, and the text
  of a `die` and a `warn`, which is perl's byte for byte (D148). A fault
  names the line its statement starts on (D34).
- **A fault exits 1**, where perl, when it dies itself, exits 255
  (D12, D13). An uncaught `die` exits as perl's does: 255, or the
  system's last error number when an `open` left one (D272); after a
  number underflowed, where perl's status is that error's, it is a
  fault (D151).
- **How many files may be open** (D413, T994): a handle for reading or
  a directory's that perl holds longer than the program can reach it (a
  structure that refers to itself) counts toward perl's limit and not
  toward Curly's. Some 250 such handles show it: perl's next `open`
  fails where Curly's works.
- **A hash keeps its keys in the order they were first stored**
  (D27). perl's order changes with every run, so any order agrees
  with it; a program that is to print the same under both sorts.
- **Nothing happens at 100 calls deep** (D67), where perl warns `Deep
  recursion`: the one run-time warning that is not a fault. `no
  warnings 'recursion';` changes nothing here and keeps perl as
  quiet; it covers the file, where perl's covers its scope.
- **`out of memory` is a fault** (D66), and a perl that runs out of
  memory as it compiles a huge constant is outside the agreement
  (D46). No test has a cap of the language's (D65).
- **Every compiled program reads four environment variables**, the
  collector's knobs (D63) and one of the matcher's for its tests
  (D240). None changes what a program prints short of `out of
  memory` and `pattern match too long`.
- **`time` is the virtual clock when `CURLY_TIME` is set** (D206), a
  fifth variable every program reads: every test sets it, so no test
  sees the real clock. And `srand()`'s seed, and the seed of a `rand`
  before any `srand`, are the runtime's own (D205), as perl's are
  perl's: only a seeded `rand` prints what perl prints.
- **A match holds memory of its own while it runs**, counted with what
  the program holds (D243): a bit for each alternation and loop of the
  pattern at each byte of the string, and some tens of bytes for each
  time round a loop of a group.
- **Where Curly faults, perl may never stop**: a loop that only the
  fault would end runs for ever under perl (T131).

## Where Curly keeps Perl, and a simpler language wouldn't

The other half of how Perlish it is: places where agreeing with perl
took work, and was done.

- **A variable is read when its operator runs** (D14): `$x + ($x =
  5)` is 10, `$total + step()` sees what `step` did, and an argument
  that is a variable is read as the sub takes it (D72).
- **Which results are integers and which floats is perl's own
  rule**, measured on 129,801 operations (D35): `1e15 + 1` is
  `1000000000000001`, `7 / 2` is 3.5, `10 ** 15` is exact.
- **Truth, the comparisons and what `&&` and `||` give are perl's**
  (D49); a boolean is 1 or 0, `"1"` or `""`, in silence (D47).
- **Every comparison a `sort` makes is perl's, in perl's order**:
  the runtime has perl's own merge, ported (D82, D83). A block that
  counts or prints shows what it shows under perl.
- **An interpolated string is a value made where it stands**, as in
  perl: `"$x-" . ($x = 5)` is `3-5` (D95); `"$#a"` interpolates
  (D93).
- **A sub that ends in `say` is worth `true`** (D70); one that
  returns nothing is undef to a scalar and no value in a list (D79);
  a block's last statement may leave its semicolon out (D75).
- **A string is characters** (D24), and what perl does to a string
  in silence stays (D15).
- **A file handle is a reference**, as perl's is (D271): copied,
  stored, handed to subs, thrown; `open` of a variable that holds one
  opens the same handle again, and every copy sees it. A file's bytes
  and characters are stdin's and stdout's (D280).
- **An uncaught `die` exits with perl's status** (D272): 2 after
  `open(...) or die` of a file that is not there, 25 after an `open`
  that worked, 255 once a read has met the end of its input. The
  language keeps perl's errno to say so.
- **A `die`'s message is perl's, byte for byte** (D142, D148): the
  list joined, `Died` when it is empty, ` at FILE line N.` when it
  does not end in a newline, on the line perl names; `return`, `last`
  and `next` in a `try` do what they do anywhere (D143); `...` is a
  `die` (D145).

## Decided, not built

What the decisions already say of steps to come. Each is proposed in
full when its step is, and its rows join the sections above then.

- **Strings, the rest** (D120): 16a to 16d (D121 to D131, D254 to
  D258) are built, and their rows are in the sections above; `printf`
  to a handle came with step 21a (D218).
- **Types, the rest** (D372): a sub's own type (D389). 25a to 25d,
  types on scalars, parameters, returns, fields, arrays and hashes, a
  reference's type with its insides, `ArrayRef[Int]` (D377), method
  calls and overrides (D383 to D388), and a type narrowed by a test
  (D391 to D397), are built: nothing a program with no annotation notices but
  the two rows of section 3, and that every array and hash is two
  words longer (D374, D378), which no program can see.
- **Objects, the rest** (step 17; D19). 17a is built, and its rows
  are in the sections above; what follows is 17b and 17c, built too. `class` as 5.42 has it, on a core
  the runtime holds, `Object`, `Role` and `Class`, of which every
  class and role is an instance (D182). Roles are wanted, and perl
  5.42 has none: an exception to D2 (D5), refereed by a perl with
  Stevan's roles (D181). Instances that are a scalar or an array as
  well as a hash, with a construction protocol a class can hook
  (D180), built at 17c as `:repr(SCALAR|ARRAY|HASH|CODE)` on a class
  with no fields, `new` copying what it is given, and the hooks left out
  (D338 to D341): no loss, perl's `class` having none, and to someone
  who blesses references, the same objects under another spelling;
  no `DEMOLISH` for now (D184); split into sub-steps (D185).
  A metaobject protocol (step 28) that looks at a class while the
  program runs and never changes it (D183). What a Perl programmer of
  `class` will meet at 17a: a class's block holds `field`, `method`,
  `my method` and `ADJUST` alone, so no `my` shared by the methods (D171;
  a `sub` there is a class method since D323); `new` on a class's name, and
  `__CLASS__->new` for `ref($self)->new` (D173); `class Name;` and a
  class's version wait (D174); `$self` is read-only (D175); an object
  printed or made a key is a fault, as any reference is (D176);
  `Object`, `Role` and `Class` are no class's names (D177); and a
  call of a method whose name some class gives a list faults where
  one value is wanted, whichever class it reaches (D172). From the
  review (D178): the program's subs are called from a class as
  `main::helper(...)`, as perl wants there; a method may not be named
  `floor`, `trim` or another of `use v5.42`'s imports; a class's name
  begins with a capital letter in every part. And by D179, Curly is
  stricter than perl's `class` on purpose wherever perl's is lax: a
  constructor that warns or guesses, a package that shows through, a
  mistake that is only a warning: so a `:param` given twice to `new`
  is a fault, where perl lets the last win (D187), and the order of
  construction stays perl's two passes, 17c leaving the construction
  protocol's hooks out (D187, D340). Roles are built (17b) and no loss,
  perl 5.42 having none; what someone who knows the roles perl will meet
  is a row above, and a role a parent already does, or a parameter's name
  twice among a class's roles, refused where that perl runs code twice or
  dies building the object.
- **Regexes** (steps 19, 20; 20 cut in three, and `qr` with named
  captures left for a 20d, D351). Perl's syntax and matching order, a
  subset, compiled. No `(?{ })`, no string interpolated as a pattern.
  Built at 20a to 20c: `tr`, `y`, `split` and `s///`, in the rows
  above: in a replacement, and nowhere else, `$1` to `$9` and `$&`
  (D352); `s///e` as one expression, `/ee` cut (D353); a place on the
  left of a changing `s///` (D354); `s///` an expression, and `!~` with
  it refused (D355). The open question of the feel is
  answered: `$_` and a loop's variable stay read-only, so only `/r` and
  a count stand there, `map { s/^\s+//r } @lines` (D360). And the
  refusal of `1 while COND;` stays, its words made true (D361).
- **The core is small** (D22): processes are libraries, each by
  proposal. Of files, what step 21c left out waits for a program to
  ask (D399): `stat`, `chdir`, `glob`, links.
- **What perl doesn't have** (D5): gradual types, erased before perl
  sees the file; a metaobject protocol; concurrency.

## Decisions that say nothing here

Accounted for, with nothing a Perl programmer would notice: how the
project is run, how the compiler and the runtime are built, and
decisions since retired.

D1, D3, D4, D6, D7, D8, D9, D10, D11, D25, D28, D29, D30, D31, D32,
D64, D71, D86, D90, D94, D96, D97, D98, D106, D140, D141, D149, D161, D164,
D186, D170, D210, D220, D223, D282, D225, D226, D235, D237, D238, D241, D242,
D324, D325, D326, D327, D328, D329, D332, D334, D335, D336, D337,
D338, D339, D340, D342, D343, D367, D370, D371, D373, D375, D376,
D378, D379, D380, D381, D382, D383, D384, D385, D386, D387, D388,
D389, D390, D391, D392, D393, D394, D395, D396, D397, D398, D405, D408.

## What this leaves out

- Every row marked **Later** in [`SURFACE.md`](SURFACE.md): not a
  difference, only not built. A program that uses one is refused
  today.
- The words of each refusal and fault: [`LANGUAGE.md`](LANGUAGE.md).
