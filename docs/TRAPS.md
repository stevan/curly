# Traps

Places where the obvious implementation runs, doesn't fault, and
prints something perl doesn't: a WRONG (D2). Each was run under perl
(5.38.2 first, and again under 5.42.0 by step 0, on 2026-11-24: every
row here is what 5.42 does), and each names
the step that has to deal with it and the way out proposed.
[`briefs/claims.py`](briefs/claims.py) holds every row as a program
and reruns them all: start there when the perl changes. A step's
builder reads its rows first, and each row becomes at least one golden
test. A trap found later is added here, with its program, before it is
fixed.

Most of these came from one adversarial review of the first draft of
this design, which is the argument for doing that again at every large
step: the draft's author had the rule in front of them and still
wrote down four things about perl that perl refuted.

The way out is one of: **agree** (do what perl does), **fault**,
**refuse**. In that order of preference, except where agreeing means
rebuilding something D17 to D22 cut.

## Reading and evaluating

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T1 | `my $total = 5; sub step() { $total += 100; return 1 } say $total + step();` | `106` | 5, 8 | Agree: a variable operand is read when the operator runs (D14) |
| T2 | `my %c = (n => 0); sub inc() { $c{n}++; return $c{n} } say join ",", $c{n}, inc(), $c{n};` | `1,1,1` | 12 | Agree: the same for an element (D14) |
| T3 | `my $n = 0; my @s = sort { $n++; $a <=> $b } (5,3,8,1,9,2,7); say $n;` | `14` | 10 | Fault on an effect in a comparator, or port perl's merge (D14) |
| T4 | `say join ",", sort { length($a) <=> length($b) } qw(bb a ccc dd e fff);` | `a,e,bb,dd,ccc,fff` | 10 | Agree: `sort` is stable; C's `qsort` isn't |

## Aliases (D17)

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T5 | `my @a=(1,2,3); for my $x (@a) { $a[0] = 9; say $x }` | `9 2 3` | 9 | Fault: `@a` is frozen |
| T6 | `my @a=(3,1,2); for my $x (sort { $a <=> $b } @a) { $a[0]=7; $a[1]=7; $a[2]=7; say $x }` | `7 7 7` | 10 | Fault: frozen through `sort`; the same through `grep`, `reverse`, a slice, a ternary, `(@a, @b)`, `($a[0], $a[1])` |
| T7 | `my %h=(a=>1); for my $v (values %h) { $h{a} = 9; say $v }` | `9` | 12 | Fault: frozen through `values`, `%h` in a list and a hash slice; not through `keys` |
| T8 | `my @a=(1,2,3); say join ",", map { $a[2] = 8; $_ } grep { 1 } @a;` | `1,2,8` | 10 | Fault: `map` and `grep` freeze as `foreach` does |
| T9 | `my @a=("ab","cd"); for my $x (@a) { chop $x } say "@a";` | `a c` | 9, 16 | Refuse: also `substr($x, 0, 1, "Z")`, `undef $x`, `($x) = ("q")` |
| T10 | `my @a=(1,2); my @b = sort { $a = 5; 0 } @a; say "@a";` | `5 2` | 10 | Refuse: `$a` and `$b` are read-only |
| T11 | `my @a=(1,2); my @s; for my $x (@a) { push @s, sub { $x } } $a[0]=9; say $s[0]->();` | `9` | 14 | Refused until step 14 proposes |
| T12 | `my @a=(1,2); my @r; for my $x (@a) { push @r, \$x } ${$r[0]} = 7; say "@a";` | `7 2` | 13 | Refuse |
| T13 | `my ($p,$q)=(1,2); for my $x ($p,$q) { $p = 7; say $x }` | `7 2` | 9 | Refused until step 9 proposes |
| T14 | `my $x = 10; my $f = sub { $x }; for $x (1,2) { say $f->() }` | `10 10` | 9 | Refuse a `foreach` with a variable that isn't `my` |
| T15 | `sub show() { say $_ } for (1..2) { show() }` | `1 2` | 10 | Refuse `$_` outside the block that binds it |

## Context (D18)

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T16 | `sub a() { my @a = (42); return @a } my $x = a(); say $x;` | `1` | 10 | Fault |
| T17 | `my @a=(7,8,9); sub f($c) { return $c ? @a : 0 } my $v = f(1); say $v;` | `3` | 10 | Fault: list-shaped through `?:`, `\|\|`, `//`, `do` |
| T18 | `sub f() { my @r = (5,6,7); } my $v = f(); say $v;` | `3` | 10 | Fault: a list assignment is list-shaped |
| T19 | `sub f($x) { if ($x) { "yes" } } say "[", f(0), "]";` | `[0]` | 8 | Fault: a sub that ends in a compound statement has no value |
| T20 | `sub f() { return (1,2,3) } f(); say "ok";` | `ok` | 10 | Agree: void is a third context, and nothing faults under it |
| T21 | `my @a=(1,2,3); say "x" . @a; say -@a; say uc(@a);` | `x3`, `-3`, `3` | 9 | Agree: an array in a scalar operand is its count |
| T22 | `my @a=("%s-%s",2,3); say sprintf(@a);` | `3` | 16 | Agree, or refuse an array as `sprintf`'s format |
| T23 | `say reverse("abc"); say scalar reverse("abc");` | `abc`, `cba` | 10, 16 | Agree: `reverse` is by context |

## Parsing (D21)

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T24 | `say 010;` | `8` | 0 | Refuse a leading zero until step 2; `say 08;` doesn't compile in perl |
| T25 | `say (1+2)*3;` | `3`, and a warning | 1 | Refuse: a builtin, brackets, then an operator |
| T26 | `my $x = 5; say $x -1;` | nothing; dies (`$x` taken as a filehandle) | 5 | Refuse the shapes perl reads as a handle |
| T27 | `say - -5;` | `5`; `say --5;` doesn't compile | 1 | `--` and `++` are tokens |
| T28 | `sub q($x) { return $x * 2 } say q(5);` | `5` | 8 | Refuse a sub named for anything perl knows |
| T29 | `sub dbl(@x) { return map { $_ * 2 } @x } my @s = sort dbl(3,1,2); say "@s";` | `3 1 2` | 10 | Refuse `sort NAME(...)` |
| T30 | `sub f($c) { my $x = 10 if $c; $x++; return $x } say f(1); say f(0); say f(0);` | `11 1 2` | 5 | Refuse `my` under a modifier |
| T31 | `for my $i (1..3) { my $n = $i * 10; sub get() { return $n } say get(); }` | `10 10 10` | 8 | Refuse a named sub inside a block |
| T32 | `for my $i (1..3) { { last; } say $i }` | `1 2 3` | 6 | D59: refuse an unlabelled `last` or `next` whose nearest loop, as perl counts them, is a bare block. (The plan's first reading was to agree) |
| T33 | `say 2 == 2 == 2 ? "y" : "n"; say 1 < 5 < 3 ? "y" : "n";` | `y`, `n` | 4 | Refuse chained comparisons until proposed; read left to right they give `n`, `y` |
| T34 | `say "cost: $$";` | the process id; and `say "user@example.com";` doesn't compile | 3 | Refuse an unescaped `$` or `@` in a double-quoted string until step 16 |

## Numbers (D23)

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T35 | `my $x = 1e15; say $x; my $y = $x + 1; say $x;` | `1e+15`, `1000000000000000`. The same from 10^15 up to 2^53 - 1 and for no other value: `9007199254740992.0` and `1e16` print one way whatever came before, and so does everything below 10^15. The mark also shows through `-$x` and `--$x`, whose answers are an integer after it and a float before | 2 | Fault on making a whole Num from 10^15 to 2^53 - 1 a string (step 2's proposal, Q1; D23 said 10^15 or more) |
| T36 | `say 4000000000000000/2; say 18014398509481984/2;` | `2e+15`, `9007199254740992` | 2 | The model enumerates `/` |
| T37 | `say 10**15; say 7**20; say 2**50;` | `1000000000000000`, `79792266297612001`, `1.12589990684262e+15` | 2 | The model enumerates `**` |
| T38 | `say "1e16" + 1; say 1e16 + 1;` | `10000000000000001`, `1e+16` | 3 | Fault on such a string used as a number |
| T39 | `say 9007199254740993 == 2**53 ? "eq" : "ne";` | `eq` | 4 | Agree: an Int and a Num compare as floats; step 4 has a model |
| T40 | `say -10 % 3e19; say 7 % 0.5;` | `3e+19`; dies | 2 | Fault on `%` with an operand outside Int; agree on truncation |
| T41 | `say join ",", "08".."11"; say join ",", "a".."e";` | `08,09,10,11`, `a,b,c,d,e` | 10 | Fault on a string as a range's end |
| T42 | `my ($p, $q) = ([], []); say $p <=> $q;` | `-1` or `1` | 13 | Fault: only `==` and `!=` between two references |
| T43 | `my $x; my $y = $x--; say defined $y ? "[$y]" : "undef";` | `undef`; with `++`, `[0]` | 5 | Agree; and `*=` on undef warns where `+=` doesn't |
| T44 | `my $s = "ab"; $s--; say $s;` | `-1`, no warning | 5 | Fault: `--` on a string that isn't a number, as `++` |

## Strings (D24)

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T45 | `use utf8;` and, on a later line (T73), `say uc("straße"); say length(uc("straße"));` | `STRASSE`, `7` | 3 | Fault on case-mapping a code point past ASCII, until a step brings perl's tables |
| T46 | `say "12" & "10"; say "12" &. "10";` | `8`, `10` | 22 | `&` is numeric under `use v5.42`; `&.` and its kin are cut |
| T47 | `say -"foo"; say -"-foo";` | `-foo`, `+foo` | 3 | Fault: unary minus on a string that isn't a number |

## Reading that writes (step 13)

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T48 | `my $h = {}; my $x = $h->{a}{b}; say exists $h->{a} ? "made" : "no";` | `made` | 13 | Fault on reading through a missing key |
| T49 | `my %h; for my $x ($h{l}->@*) { } say exists $h{l} ? "made" : "no";` | `made` | 13 | The same, in `foreach`, `map`, `keys` |
| T50 | `my @a; my $t = $a[3][0]; say scalar(@a);` | `4` | 13 | The same |

## Accepted by the obvious parser, refused by perl

The first half of D2: a program the compiler accepts is a program perl
accepts. Each of these is a compile error in perl, so each is a
refusal here, with a test.

| | Program | perl says | Step | Way out |
|---|---|---|---|---|
| T51 | `say 1 <=> 2 == -1;` | syntax error | 4 | Refuse: `<=>`, `cmp`, `==` and `..` don't associate; also `1 .. 2 .. 3` |
| T52 | `say 0 < $o isa P;` | syntax error, though `$o isa P == 1` parses | 17 | Refuse: `isa` sits above the relationals and doesn't mix with them |
| T53 | `try { ... } catch { ... }` | `catch block requires a (VAR)` | 15 | Refuse |
| T54 | `my %h = map { "$_" => 1 } @a;` | syntax error; `map {; ...}` and `map +( ... ),` work | 10 | Refuse the shapes perl guesses wrong (D21) |
| T55 | `sub n(:$x) { }` | `A signature parameter must start with '$', '@' or '%'` | 8 | Refuse: tree-sitter-perl accepts it, which is why a grammar is no oracle |
| T56 | A subclass method that reads its parent's `field $x` | `Global symbol "$x" requires explicit package name` | 17 | Refuse: fields are lexical |
| T57 | `my $s = "ab"; say($s x3);` | `Bareword "x3" not allowed` | 3 | Refuse: `x` needs a space before a digit here |

## Found by reading Crayon

Crayon's grammar, tree and plan were read against this design after
the first fifty; these are what they showed.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T58 | `my $x = 5; { my $x = $x // 9; say $x }` | `5` | 5 | Agree: the right side is resolved before the new `$x` exists |
| T59 | `for my $i (1..3) { my @r = map { last if $_ == 2; $_ } (1,2,3); say $i } say "done";` | `done` | 10 | Refuse `last` and `next` in a `map`, `grep` or `sort` block |
| T60 | `sub f() { next } for my $i (1..3) { f() if $i == 2; say $i }` | `1 3`, and a warning | 8 | Refuse loop control that isn't inside a loop of the same sub |
| T61 | `my $a = 5; my @s = sort { $a <=> $b } (3,1,2); say "@s";` | `2 1 3`, and a warning | 10 | Refuse `my $a` and `my $b` |
| T62 | `say 65.66.67;` | `ABC` | 2 | Refuse a number with two dots |
| T63 | `my %h = (010 => "a", 0x10 => "c"); say join ",", sort keys %h;` | `16,8` | 12 | Agree: the key is the number, as a string |
| T64 | `my $i = 5; do { say $i; $i++ } while ($i < 3);` | `5` | 6 | Agree if `do BLOCK` comes in: the block runs first |
| T65 | `sub f() { try { 42 } catch ($e) { 0 } } say "[", f(), "]";` | `[42]` | 15 | Fault (D18): a sub that ends in `try` has no value |
| T66 | `"abc" =~ /b/; say "xbx" =~ // ? "y" : "n";` | `y`: the empty pattern is the last one used | 19 | Refuse the empty pattern |
| T67 | `use utf8;` and, on a later line (T73), `say "٣" =~ /^\d$/ ? "digit" : "no"; say "a\n" =~ /a$/ ? "match" : "no";` | `digit`, `match` | 19 | Agree |
| T68 | `my $x = (4,5,6); say $x;` | `6`, and two warnings | 9 | Refuse (D15) |
| T69 | `say -foo;` | `-foo` | 3 | Refuse a bareword |
| T70 | `sub f() { ... } f();` | dies, `Unimplemented at FILE line N.` | 15 | Agree, as a `die`, or refuse until then |
| T71 | `my $name = "x"; say "$name's";` | `x's`, in silence (5.38 read `$name::s`, warned twice and printed an empty line) | 16 | Agree |

## Found at step 0

Building `say 42;` and rerunning everything above under 5.42. T72's
first half, T73 and T74 came from the builder's own probes. T75 and
T72's second half came from an adversarial review of the step's
language, a reader given its definition and perl and asked to break
it: both were programs the compiler as first built accepted and got
wrong. The reviewer also found that a file of 2^32 lines wraps perl's
line counter back to 1, with the same result as `# line 1`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T72 | A first line `#!/usr/bin/perl -n`, then `use v5.42; say 42;` | nothing, stdin being empty; once for each line of stdin otherwise. With blanks before the `#!`, the same. `#!/bin/echo hello` there, and perl runs `echo`. **And on any line perl calls line 1**: after `use v5.42; say 1;`, the lines `# line 1`, `#!perl -n` and `say 2;` print `1` alone, and `perl -c` sees nothing wrong | 0 | Refuse every line that starts `#!` (D33). After code on its line it is a comment, to perl too |
| T73 | `use v5.42;` and then, on one line, `use utf8; say uc("straße");` | doesn't compile: `Use of non-ASCII character 0xC3 illegal when 'use source::encoding "ascii"' is in effect`. On the line after `use utf8;`, it runs. In a comment with no `use utf8`, the same error | 3 | Refuse a character past ASCII on any line up to and including the one that says `use utf8;`, comments included |
| T74 | `# line 100 "other.pl"` on a line of its own, then `say 42; die "x";` | `42`, and the `die` says `x at other.pl line 101.` With `#line 100`, the same line and this file. Indented, or with more words after the number, it is a comment | 15, 16 | To be proposed with `die` and `__LINE__`: refuse a comment perl reads as a line directive. Until then the only thing a directive could change on stdout was which line is line 1 (T72), and that is closed; a fault's line is the language's own (D12) |
| T75 | `use v5.42#c`, then `;` on the next line, then `say 42;` | doesn't compile: `Can't locate v5.pm in @INC`. With a space before the `#`, it prints `42` | 0 | Refuse a version literal that isn't followed by a blank or `;`: perl decides it is a version by that one character |

## Found at step 1

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T76 | `say (1 +` and, on the next line, `2);`. Or `say (1 + 2)` with its `;` on the next line, or after a comment | `3`, and a warning as it compiles: `say (...) interpreted as function`. With the bracket hard against `say`, or after two blanks, a tab or a newline, no warning; nor when the `)` and the `;` are on the line the `(` is on | 1 | Refuse `say`, one blank and a bracket unless the statement ends on that line. perl makes the check by reading along the line of text, not by parsing |

A review of this step's language, with a model of its own, found no
other: `briefs/step1-review/`. Two things it noted that a later step
will want. perl sometimes prints an Int on a line where the language
has already faulted, because perl went through an unsigned or a float
and came back: `say - - (-9223372036854775807 - 1);` prints
`-9223372036854775808`, and `say 0 * (9223372036854775807 + 1);`
prints `0`. The language faults at the inner operation, which D12
allows; step 2's model must not take perl's line for an answer there.
And perl compiles some shapes slowly: brackets nested 100,000 deep
round a `% 0`, which it can't fold, take `perl -c` 21 seconds, so a
test of that shape would run into the oracle's time limit.

Not traps, since no obvious parser takes them, but each is what perl
does where the language refuses: `say 2 * *3;` reads `*3` as a glob,
warns and prints `0`; `say * 2;` prints `*main::2`; `say % 2;` and
`say(());` print an empty line, in silence.

## Found proposing step 2

From perl's source (`pp.c`, `sv.c`), then run. `briefs/step2-perl-
numbers.py` is the rule and `briefs/step2-history.pl` the search for
where a number's past shows.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T77 | `say 10 ** 4611686018427387904; say 9 ** 4611686018427387904;` | `0`, `1`: perl asks whether (bits in the base) times (the power) is at most 64, in a 64-bit unsigned, and for a vast power the product wraps, so it takes the integer path and the answer is whatever is left modulo 2^64. `3 ** 9223372036854775807` is `Inf` | 2 | Fault: the rule asks the same question of the true product, and the float answer is not finite. A bug in perl, to all appearances |
| T78 | `say 00.5; say 0x1.8; say 1.5 .5;` | `05`, `18`, `1.55`: a dot after a whole literal is concatenation, and `1.5e3.2` is `15002` | 2, 3 | Refuse a number hard against a dot or another number (with T62); step 3 says what a dot after a blank is |
| T79 | `my $x = 0.0; say atan2(0, -$x);` and the same with `my $t = $x + 1;` in between | `3.14159265358979`, then `0`. The negation of a float zero is a negative zero, unless the zero has been used as an integer, when it is an integer zero. `say` prints `0` for both; `sprintf("%g")` prints `-0` for one; `(-$x) ** -1` is `-Inf` or `Inf` | 16, 22 | The second place a number's past shows. Fault on a negative zero given to `atan2` or formatted with `%g`, `%e` or `%f`; and no infinities (Q3) or a fault on zero to a negative power |
| T80 | `say 1e10 * 1e9; say 1e10 * 1e10;` | `10000000000000000000`, `1e+20`: whole floats are multiplied as integers, and the answer is an exact unsigned integer when it fits one and a float when it doesn't | 2 | Fault from 2^63 to 2^64 - 1, where perl's answer is an unsigned integer; a Num beyond (Q2) |
| T81 | `say 9223372036854775808; say 18446744073709551616; say 1e400;` | `9223372036854775808`, `1.84467440737096e+19`, `Inf`: a literal too large for its kind becomes the next kind, in silence | 0, 2 | Refuse a digits-only literal past 2^63 - 1 (step 0 does), and a float literal that isn't finite |
| T82 | `say 1_e3;`, and `1e_3`, `1__0`, `0x_ff`, `0_17`, `1_.5`, `1.5_` | The number, and `Misplaced _ in number` as it compiles. `1_000`, `1.5_0`, `1e1_0` and `0xff_ff` are silent | 2 | Refuse an underscore that isn't between two digits (D15) |

Not traps, but perl's answers where the proposal faults: `-7 % 9**9**9`
is `Inf`; `NaN <=> 1` is undef; `1e20 % 7` is 2, by `fmod`, where
`1e19 % 7` is 3, by integers.

## Found proposing step 3

`briefs/step3-strings-as-numbers.py` asks perl for every answer it can
give for a string where a number is wanted.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T83 | `my $s = "3.0"; say $s + 9007199254740990;` and the same with `my $t = $s > 0.5;` first | `9.00719925474099e+15`, then `9007199254740993`. perl settles what a string is worth at its first use as a number, one way for a use that wants an integer and another for a float, and keeps it. `"1e16"` is the other way round (T38) | 3 | The Num and float arithmetic, which is perl's answer for a string with no past; a fault where whole-number arithmetic would differ (Q2) |
| T84 | `my $s = "12abc"; my $t = $s + 0; say $s + 1;` | `13`, and one warning, at the first use only: perl keeps the number it guessed, and says nothing the second time | 3 | Fault at the first use (D15): there is no second |
| T85 | `say -"+0"; say -"-foo"; say -"foo";` | `-0`, `+foo`, `-foo`: a minus before a string that starts with a sign or a letter changes the text. `-"12"` is the integer -12 until the string has been used as a float, and the float after | 3 | The string must be a number; the answer is a Num; a string that starts with `+` faults (Q2) |
| T86 | `say length "\x"; say length "\x{}";` | `1`, `1`: a NUL, in silence. `"\q"` and `"\8"` warn and give `q` and `8`; `"\-"` gives `-` in silence | 3 | Refuse `\x` without digits and a backslash before any letter or digit that isn't an escape (Q5) |
| T87 | `say length "abc" + 1;` | `1`, and a warning: without brackets a named operator's argument runs over arithmetic. `length ("abc") . "de"` is `3de`: with brackets, hard against or not, they are the whole argument | 3 | Agree: perlop's row for named unary operators. The first is then a fault, `"abc" + 1` |
| T88 | `say length(chr(55296)); say chr(65534);` | `1`; then the character and a warning, `Unicode non-character U+FFFE is not recommended`. A surrogate and a number past U+10FFFF are built in silence and warned of when printed; under `use open` they print as the text `\x{D800}` | 3 | A character is a Unicode scalar value: `chr` faults otherwise. Printing a noncharacter faults (Q4) |
| T89 | `say "a" x -1; say "a" x 1e30; say "a" x 2.7;` | An empty line and `Negative repeat count does nothing`, twice (the second count having overflowed); `aa` | 3 | Fault on a negative count and on one too large; cut a fraction off, as perl does |
| T90 | `say "a".5; say 1 . .5;` | `a5`, `10.5`: after a value a dot is an operator, whatever follows it | 3 | Agree: the lexer knows whether a value or an operator comes next (D29) |

## Found by the review of step 2

A reader given step 2's definition, and the claim that a number's past
shows in two places only (T35, T79), with perl.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T91 | `say 1.000...0;` with 249 zeros: a decimal literal of 251 characters | Nothing: `Number too long`, as it compiles. 250 characters are read. Underscores aren't counted, and a hex literal may be any length | 2 | Refuse a decimal literal of more than 250 characters |
| T92 | `my $x = 10000000000000000; say $x + 1.0;` and the same with `my $t = $x / 3;` first | `10000000000000001`, then `1e+16`. When both operands carry a float, `+`, `-` and `*` work in floats, and an Int that has been used as a float carries one if a double holds it exactly. `2**53 + 1` and `2**63 - 1` don't change; `/`, `%` and `**` don't. A copy carries it, and so does `1.0` in a sub called twice | 5 | Fault: a whole number of 2^53 or more that is exactly a double, with a whole Num or a string (step 3's Q7, amending D35) |
| T93 | `my $x = -9007199254740991.0; $x--; say $x - 1;` and the same with `my $t = $x % 7;` before the `$x--` | `-9.00719925474099e+15`, then `-9007199254740993`: `--` on a Num subtracts as a float, unless the Num has been used as an integer. `++` asks each time, and doesn't change | 5 | `--` on a whole Num gives a Num, and faults when the answer reaches 2^53; what T79 and D36 fault on covers the rest (`1.0` decremented is a zero whose negation has a sign; `-999999999999999.0` decremented is in the window) |

The sign of a zero (T79) shows in more places than `atan2` and
`sprintf("%g")`: `pack("d")`, `sprintf("%a")`, `POSIX::copysign` and
`signbit`. And `Data::Dumper` reads the integer mark directly, printing
`'5'` for a Num 5 and `5` once it has been used as an integer: a
module, and a reason to be careful when one is proposed.

## Found building step 3

The model's tests, held to perl, and the hand tests found these after
the proposal was agreed. Each is a refusal or a fault where the
proposal had perl's answer, or none.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T94 | `say length - 5;` and `say length-5;` | `2`, and `Warning: Use of "length" without parentheses is ambiguous`, as it compiles. `length -5` is silent: perl goes by the blank before the sign and the lack of one after. With the sign on the line below it goes by how that line begins: a sign in the first column warns | 3 | Refuse a sign after a named unary operator unless it is on the name's line, with blanks before it and none after (D41) |
| T95 | `say "\x4 ";` and `say "\18";` | The character and a warning: `Non-hex character ' ' terminates \x early`, `Non-octal character '8' terminates \0 early`. `"\x4"` at the end of a string, `"\x41g"` and `"\0008"` are silent | 3 | `\x` takes two hex digits or braces; an octal escape of one or two digits may not be followed by `8` or `9` (D43) |
| T96 | `say substr("abcde", -8, 2);` | An empty line, and `substr outside of string`: the piece starts and ends before the beginning. `substr("abcde", -8, 3)` ends at the beginning, and is empty in silence | 3 | Fault, as for a start past the end (D41) |
| T97 | `say substr("abc", 0, 1e30); say substr("abc", 1e30); say index("abc", "c", 1e30);` | `ab`, `c`, `2`, in silence: a float past the Ints is cut to whatever the machine gives | 3 | Where a whole number is wanted, the number cut toward zero must be an Int, or it faults (D41) |
| T98 | `say "a" x -0.5;` and `say ord chr(-0.5);` | An empty line and `Negative repeat count does nothing`; `65533` and `Invalid negative number (-0.5) in chr`. perl tests the number before cutting it to 0. `"a" x "-0.5"`, a string, is silent | 3 | A count or a character number below zero faults before it is cut, a string's too (D42, D44) |
| T99 | `say "a"x 3; say "c" x.5; say "d" x"2"; say "a" x= 3;` | `aaa`, an empty line, `dd`; the last doesn't compile, `x=` being an assignment | 3 | Agree on the first three: after a value `x` is the operator, whatever it is hard against but a digit (T57). Refuse `x=` as the operator it is |

## Found by the review of step 3

A reader who hadn't seen the builder's model wrote one of its own from
the proposal, and ran it against perl: 2.9 million statements with
literal operands, and 82 million cases of one value used two ways. It
found twelve things. Eight the build had found for itself by then
(T94 to T98); these are the other four. Its model and generator are
kept, `briefs/step3-review/`, and the compiler agrees with them and
with perl on the statements `compiler.py` there draws.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T100 | `say ("(");` and `say (")" . "a");` | `(` and `)a`, each with `say (...) interpreted as function`: after `say`, one space and a bracket, perl looks for the closing bracket in the text of the line, and counts one inside a string or a comment. `say("(");`, two spaces, or a tab: silent | 3 | T76's rule by the text, as perl has it: the brackets close on the line, counted as characters, and `;` follows |
| T101 | `say(("a") x 3);` and `say "before"; say(("") x 9223372036854775807);` | `aaa`; then `before`, `Out of memory during list extend`, and exit 255. In `say`'s list of arguments, `x` with its left operand in brackets repeats a list: three values, or 2^63 of them. `say +("a") x 3` is the same; `length(("a") x 3)` and `("a") x 3 . ""` repeat a string | 3 | Refuse `(...) x N` where it is the whole argument of `say` or `print`, through brackets and unary plus. Step 9, which brings lists, says what it is there |
| T102 | `say "before"; say length("b" x 999999999999999);` | Nothing at all: perl works a constant `x` out as it compiles, runs out of memory doing it, and stops before the program starts (`panic: fold_constants`). The language prints `before` and faults: **not the beginning of what perl prints**, which D12 promises | 3 | D46: a perl that runs out of memory as it compiles is outside D12's promise. Every count is a constant until step 5; after that only a constant count is affected. No test asks perl for more than a megabyte; one count past what a string can be at all, 2^63 - 1 of `ab`, perl refuses as it runs, and that is test 148 |
| T103 | `my $x = "1.99999999999999999"; say substr("abcdefgh", $x);` and the same with `my $t = $x + 0.5;` first | `bcdefgh`, then `cdefgh`. Where a whole number is wanted, perl takes the digits before the point of a string it hasn't used as a float, and the double, cut, of one it has; and this string's double is 2. `"ab" x "0.99999999999999995"` is empty, or `ab`; `chr` goes the other way round | 3 | Where a whole number is wanted, a string with a point whose digits before it are not its number cut toward zero faults (D40) |

## Found proposing step 4

`briefs/step4-comparisons.py` asks perl for every comparison, test of
truth, and use of a boolean as a number, under every past of each
operand. Nothing there turns on a past that D40 doesn't already fault.
These are about how perl reads the words.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T104 | `say(0 \|\| ("a") x 3);` and `say(1 ? ("a") x 3 : "b");` | `aaa` both, as three values: the list that `say`'s argument is (T101) reaches the right operand of `\|\|`, `&&`, `//`, `or` and `and`, and both branches of `?:`. Not the left operand, and not through `xor`, `!`, a comparison or a dot | 4 | T101's refusal follows the same path down |
| T105 | `say "before"; say undef * 2;` and `say undef + 1;` | `before`, an empty line and `Use of uninitialized value in say`: `undef` takes an argument, and `*2` is one to it, a glob. `% 2` is a hash. `undef + 1`, `- 1`, `< 1`, `<=> 1`, `x 3`, `/ 2` and `.5` don't compile. `undef == 1`, `undef . "a"`, `undef // 1` are read as written | 4 | Bare `undef` may be followed by `)`, `,`, `;`, `?`, `:` or a logical operator, and by nothing else; elsewhere it is written `(undef)` |
| T106 | `say 0 or 2;` and `say true and false;` | `0`, with `Useless use of a constant`; `1`, with nothing at all. `or`, `and` and `xor` bind more loosely than `say` does: it is `(say 0) or 2` | 4 | Refuse a word operator after `say`'s argument; inside brackets, `say(0 or 2)`, it is the argument's |
| T107 | `say(not 0 \|\| 1);` and `say(not(0) \|\| 1);` | An empty line, then `1`: `not` takes everything to its right that binds tighter, unless a bracket follows it, and then the bracket is all it takes. `not (0) + 1` is 2 | 4 | Q5: refuse an operator that binds tighter than `not` after `not (...)`, or agree with perl |
| T108 | `say 1 != 1 == 0;` | An empty line: perl chains it, `(1 != 1) && (1 == 0)`, where reading from the left gives `1`. `1 < 2 == 1` isn't a chain, the two being of different rows, and `1 == 2 <=> 3` doesn't compile (T33, T51) | 4 | Refuse two operators of one row with no brackets between them |

## Found building step 4

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T109 | `say substr("abcdef", not 0, 1);` and `say index("abcabc", "c", 0 or 3);` | `abcdef`, in silence: `not` takes a list, and takes `0, 1`, so this is `substr("abcdef", "")`. The second doesn't compile: `or` binds more loosely than the commas | 4 | In a list of arguments a word operator is in brackets of its own (D51) |

## Found by the review of step 4

A reader with only the proposal's words and perl, on the step 3
reviewer's model extended: 1.26 million random statements over the
whole grammar, 950,000 comparisons, and a search of pasts by another
method than the builder's (every state perl can put a variable in,
found breadth-first through 134 kinds of use, then every look in
every state: 18 million looks, and 207,000 whole programs). **The
claim that no comparison, test of truth or boolean turns on a past
the language doesn't fault was not refuted.** Two findings: the word
operators in a list of arguments, which the build had met (T109), and
this one.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T115 | `say(!(undef) == 1);` and `say(! defined 1 == 0);` | `1` each, and as it compiles, `Possible precedence problem between ! and numeric eq (==)`: new in perl 5.42. It warns when an unbracketed `!` is the left operand of `== != < > <= >=` or `eq ne lt gt le ge`, unless it has folded the `!` to a constant (`!1 == 0` is silent) or the right operand is a `!` too; not for `<=>` or `cmp`. With variables every `!$x == $y` warns | 4 | Refuse an unbracketed `!` on the left of any comparison, a unary plus before it or not (D50) |

## Found proposing step 5

`briefs/step5-increments.py` asks perl what `++`, `--` and the
assigning operators leave in a variable, under seven pasts of it.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T110 | `my $x = 3; say(($x \|\| 0) + ($x = 5));` and `say(($x++) + ($x = 5));` | `10`, then `8`. `\|\|`, `&&`, `//` and `? :` give the variable itself when it is the operand they give, and so do brackets, `+$x`, `=`, `+=` and `++$x`: it is read when `+` runs, after the assignment. `$x++` and `-$x` give values; so does `$x . ""` beside anything but another dot (T117) | 5 | Agree (D14): where the value is one of two operands, the generated C keeps a pointer to it |
| T111 | `my $x = 5; say($x -1);`, `say $x +$y;`, `print $x .5;`, `say $x ++;` | The first three die as they run, `Can't use string ("5") as a symbol ref`: perl takes a variable that comes first after `say` or `print`, brackets or not, for a file handle when what follows the blank after it could begin a value. The last, `say(($x -1))` and `say $x <true` don't compile. `say $x - 1`, `say $x-1`, `say +$x -1` and `say $x ?1 : 2` are fine (T26) | 5 | Refuse, by perl's own list, less `?` (which its source lists, and which is fine): after the blank, a sign hard against what follows it, a dot and a digit, `*`, `%`, `<` or `&` hard against a name, `/` hard against anything but `=` or `/` |
| T112 | `my $x = 5; if ($x = 6) { say $x }` | `6`, and `Found = in conditional, should be ==`, as it compiles. Also for `($x = 6) && ...`, `\|\|`, `//`, `? :`, a modifier, `if (my $y = 6)`, `$x = true`, `$x = 2 + 3`, and `if (1 && ($x = 6))`, which perl has folded first. Not for `$x = $y`, `$x = undef`, `$x += 1`, under `xor`, in `say(!($x = 6))`, or in an `elsif` after `if (0)`. Under `!`, `not` or a unary plus *in a condition* it warns (`if (!($x = 6))`, `say(!($x = 6) && 1)`): perl takes the `!` away and tests the other way. And `$x = 1 and $y = 2;` warns, of the first | 5 | D53: refuse a `=` with no variable on its right wherever it is tested for truth, through `!`, `not` and `+` |
| T113 | `my $s = "009"; $s++; say $s;` and the same with `my $t = $s + 0;` first | `010`, then `10`: `++` on a string of digits makes the next string, of the same width, until the string has been used as a number. `"12"` is the string `13` or the integer; `"aa"` is `ab`, `"zz"` is `aaa`, `""` is 1, and `"ab"--` is -1, all in silence. `1e16--` warns `Lost precision when decrementing` and changes nothing | 5 | A numeric string stepped is a Num, and faults if it is digits that begin with a zero, or reaches 2^53; any other string faults (T44); a Num too large to step faults |
| T114 | `my $x = 1; my $x = 2;`, `my $x = 3; $x + 1;`, `my $x = 1; say ${x};` | Each prints or does what it looks like, and warns as it compiles: `"my" variable $x masks earlier declaration in same scope`, `Useless use of addition (+) in void context`, `Ambiguous use of ${x} resolved to $x`. `say $ x;`, `($x) = 4;`, `our $o = 1;` and `my $x = 10 if 1;` are silent | 5 | Refuse each: a second `my` in a scope, a statement that only has a value, every spelling of a variable but `$name` |

## Found building step 5

The model (`t/models/var.py`) was written before the compiler, and
held to perl: it found T116 and T117. T118 came from asking perl
about a statement that spans lines.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T116 | `{ }` as a statement; `say 1; { { } } say 2;`; `say 1; { } say 2;` | The first two warn `Useless use of anonymous hash ({}) in void context` (the second prints `1` and `2`); the third doesn't compile. An empty pair of braces where a statement begins is an anonymous hash, to perl. `if (1) { }` is silent | 5 | Refuse an empty bare block; an empty block of an `if` is fine |
| T117 | `my $x = 3; say $x . "a" . ($x = 5);`, `say((1 ? $x . "" : 0) . ($x = 5));`, `say(($x . "a") . ($x = 5));` | `5a5`, `55`, `5a5`: perl joins a row of dots as one operation (`multiconcat`) and reads every piece when it runs, brackets or not, and after folding what it can. `my $y = $x . "a"; say $y . ($x = 5);` is `3a5`, and so are `($x . "a") x 1 . ($x = 5)` and `($x + 0) . "a" . ($x = 5)` | 5 | D57: refuse a concatenation in which a later piece changes a variable an earlier piece reads |
| T118 | `say 1` / `if` / `$u + 1;` on three lines, `$u` undef; the same in an `elsif (` whose test is on the next line | The warning names the line of `say`, the first of the statement, and the line of the `elsif`: not the line the test or the `if` is on | 5 | A modifier's test is at its statement's line; an `elsif`'s at the `elsif` (tests 547 to 549) |

## Found by the review of step 5

A reader with the proposal and perl, and then with the compiler
(`briefs/step5-review/`): 698,000 programs against its model before
the build, 57,000 through the compiler after it, and texts rejoined
with blanks and comments at random, which is how T128 was found. One
of these prints what perl doesn't (T129); of the rest perl warns, or
doesn't compile.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T125 | `my $x = 5; say substr($x -1, 0);`, `say index($x .5, "c");` | Neither compiles: `Missing comma after first argument to substr function`. `substr` and `index` are list operators to perl, as `say` is, and it takes a variable that comes first after one for a file handle by the same guess (T111). Their second and third arguments are fine, and so are `length(`, `uc(` and the other named unary operators | 5 | Refuse, as after `say` |
| T126 | A variable whose name is 252 characters | `Identifier too long`, and no program. 251 is fine | 5 | Refuse a name of more than 251 characters |
| T127 | `my $x =- $y;`, `$x =+ $y;` | `-2` and `2`, and `Reversed -= operator`, `Reversed += operator`, as it compiles: a sign hard after `=` with a blank after the sign. `$x =-$y`, `$x = - $y`, `$x +=- 1` and `$x ==- 1` are silent | 5 | Refuse `=`, a sign, and a blank |
| T128 | `say ("a")` and `if $x;` on the next line; `print ("a" .` with `"b") unless $x;` on the next | Each prints, and warns `say (...) interpreted as function`: T76's look along the line is for a modifier as much as a semicolon. `say ("a") if $x;` on one line is silent | 5 | T76's rule, with a modifier after the brackets as with `;` |
| T129 | `my $t = "t"; my $u = "u"; my $x = "a"; my $z = "1"; $t .= ($u = $x . $z); say $t; say $u;` | `ta1` and then `u`: **perl never assigns `$u`**. It makes one operation of the `.=` and the dot, and loses the `=` between them; 5.38 does the same. Also without the brackets, behind a unary plus, behind a test it folds (`1 ? (...) : 0`). Not with `my $w` for `$u`, which is assigned; not when the right side of `.=` is more than the assignment (`($u = $x . $z) . "b"`), not for `$t = $t . (...)`, `($u .= $x)`, `($u = $x x 2)`, or three pieces (`$u = $x . $z . $x`) | 5 | D57: refuse a `.=` whose right side is an assignment of a concatenation |
| T130 | `my $x = 9007199254740994.0; $x++; say $x;` | `9.007199254741e+15`, and `Lost precision when incrementing 9007199254740994.000000 by 1`: perl warns by where the float is, 2^53 or past it, and not by whether the step was lost. One more than 2^53 + 2 is a tie that rounds to 2^53 + 4. Its lines: `++` warns from 2^53 up and below -2^53; `--` above 2^53 and from -2^53 down | 5 | D52: fault on exactly those |

T112 has more to it, found the same way: perl warns of a tested `=`
whose right side it *folds* to a constant, a variable written in it
or not: `if ($x = 0 && $y)`, `$x = "p" . (1 || $y)`, `my $w = (1 ||
$y)`. The refusal now takes a right side for a constant when every
variable in it is behind a test with none (`0 && $y`, `1 ? 2 : $y`),
which is a little more than perl folds.

## Found proposing step 6

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T119 | `my $i = 0; while ((my $x .= "a") && $i++ < 3) { print $x, " " }`; `while ($i < 4) { $i++; next if $i == 2; my $x; $x++; print $x }`; `my $x = 5 while $i++ < 3; say $x;` | `a a a`, `111`, and an empty line with `Use of uninitialized value`: a `my` in a loop's condition or its block is undef again each time round, a `next` before it or not, and one under a `while` modifier is undef afterwards. A `my` in the first part of a C-style `for` is one variable for the whole loop, and gone after it | 6 | Agree; a `my` under a `while` or `until` modifier is refused, as under `if` (T30) |
| T120 | `while ($i++ < 3) { last + 1; }`; `last $l;` and `last "L";` inside `L: while` | The first dies as it runs, `Label not found for "last 1"`; the others leave the loop: what follows `last` or `next` is an expression for a label's name. And `last` is an expression itself: `$i == 2 and last;`, `my $x = last;`, `say last;`, `last while 1;`, `last() if ...;` all leave the loop, in silence | 6 | `last` and `next` are statements: alone, with a label, and with an `if` or `unless` modifier. Anything else is refused |
| T121 | `L: say 1;`, `M: if (...) {...}`, `outer: while`, `N : while`; `last NOPE;`; `A: B: while (...) { last A; }`; `L: while (...) { L: while (1) { last L; } ... }` | perl takes a label on any statement, in any case, with a blank before the colon. A label that names no loop round the `last` dies only when the `last` runs, `Label not found for "last NOPE"`, after whatever came first; so does `A` of `A: B:`, since only the label nearest the loop names it. Of two loops with one label the inner is meant | 6 | A label is on a loop, one to a loop, capitals, hard against its colon; a `last` or `next` that names one no loop round it has is refused as it compiles |
| T122 | `for (my $i = 0, my $j = 9; $i < $j; $i++, $j--)`; `for (...; $i < 3, $j > 7; ...)`; `for ($i + 1; ...)`; `for (...; ...; my $k = $i++)`; `foreach (my $i = 0; $i < 3; $i++)` | The first is the loop it looks like. A comma in the condition warns `Useless use of numeric lt (<) in void context`, and only its last part is tested. A first or third part that only has a value warns `Useless use of addition (+) in void context`. A `my` in the second or third part is taken, and `foreach` is `for` | 6 | Q3: a comma joins assignments and steps in the first and third parts only; `my` in the first only; the word is `for` |
| T123 | `while () { last if $i++ > 2; }`; `until () { ... }` | `4`: an empty condition is true for `while`, and `until ()` doesn't compile. `for (;;)` is the loop with no condition | 6 | Refuse `while ()`: `while (1)` or `for (;;)` says it |
| T124 | A `while` whose condition warns the second time it is tested, over several lines | The warning names the line of the last statement the block ran, not the line of the `while`: perl keeps no line for a condition, and says the one it was last at. The first time, it is the `while`'s line. In a C-style `for` it is the line of the `for`, for the condition and the third part, every time; under a modifier, the line the statement starts on (T118) | 6 | A fault in a loop's condition names the line of its `while`, `until` or `for` (D34): the language's own line, where perl's is an accident |

`do BLOCK while COND` is T64: the block runs before the test. T64 has
more to it: a `last` in that block leaves the loop *round* the `do`,
in silence (`while ($i++ < 3) { do { last; } while (0); say "in"; }`
prints nothing), and with no loop round it dies, `Can't "last" outside
a loop block`. T32 has more too: `next` in a bare block leaves the
block, as `last` does, and one `last` inside two bare blocks leaves
the inner.

## Found building step 6

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T131 | `my $i = 9223372036854775806; while ($i > 0) { $i++; say $i; }` | Without end: where the language stops with `integer overflow`, perl goes on in silence, `9223372036854775808` and up as an unsigned integer and past 2^64 as a float, and the loop the fault would have ended runs for ever. The same for any fault perl only warns of (`"zero" == 0` warns once and is true). Run by a test it filled 19 GB of disk in two minutes, and a checker that kept perl's output in memory would have filled that | 6 | A fault test's loop is counted by something the fault doesn't touch. And the harness doesn't trust that: a test that prints past a limit is stopped by the system, in `t/run.sh` and in `t/checks.py` |

## Found proposing step 8

T1, T19, T28, T31, T55 and T60 are this step's from before. T1 has
more to it: an argument is read late as an operand is (`show($x,
set())`, with `set` making `$x` 9, hands `show` 9; `show($x, $x++)`
hands it 2 and 1; `show($x + 0, set())` hands it 1), and what a sub
returns is a copy (`get() + step()` is 6 where `$total + step()` is
106). T28 has more: perl warns as it compiles of a sub named for one
of the words `use v5.42` brings in (`trim`, `true`, `ceil`,
`indexed`), calls `BEGIN`, `END` and `AUTOLOAD` by itself, and takes
`x`, `any`, `main` and `STDOUT` as names without a word. T31: a sub in
a bare block or an `if` is as one at the top; one inside another sub
warns `will not stay shared`. T60: `last OUT;` in a sub leaves the
caller's loop, with a warning.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T132 | `my $x = "a"; sub ch() { $x = "b"; return "c" } say $x . "-" . ch();`; `say(($x . "-") . ch());`; `$t .= $x . ch();` | `b-c`, `b-c`, and `tbc`: T117 through a call. The row of dots is one operation, and reads `$x` after `ch` has run. `$x . ch()` is `bc` both ways (D14) | 8 | Q3 of step 8: refuse a concatenation in which a later piece calls a sub that can change a variable an earlier piece reads |
| T133 | `sub f() { return; } sub g($x = "default") { ... } say g(f());`; `say f();`; `my $v = f();` | `g`'s default: a sub that returns nothing is no argument at all. `say f();` is an empty line, in silence. `$v` is undef. A sub with an empty body is the same | 8 | Q5 of step 8: undef to a scalar call, as perl; a fault where perl wants a list, until step 10 |
| T134 | `bump(); my $x; say defined($x) ? "d[$x]" : "u"; sub bump() { $x++ }` | `d[1]`: a `my` at the top level doesn't empty its variable, and a sub written after it may be called before it runs. (A sub written *before* the `my` can't name the variable at all) | 8 | Agree: a file variable has a slot of its own, undef as the program starts, and its `my` stores nothing |
| T135 | `sub e($p) { return $p + 10 } my $n = -e(2);`; `say 5-f(2);` | undef, in silence: `-e` is the file test, of a file named `2`. So for 26 letters, `b c d e f g k l o p r t u w x z A B C M O R S T W X`. `- e(2)`, `-(e(2))` and `-ee(2)` are -12. `5-f(2)` doesn't compile | 8 | Refuse a minus hard against a name of one letter |
| T136 | `say f (1); sub f($x) { ... }`; `say v65(); sub v65() { ... }` | Neither compiles, and both do with the `sub` first: `f` is taken for a file handle, and `v65` for a version string. `say f(1);`, `say F(1);`, `my $r = f (1);` and `f` on one line with `(1)` on the next compile either way round | 8 | Refuse a blank between a call's name and its bracket after `say` or `print`; refuse `v` and digits as a sub's name |
| T137 | `sub f($x, $y) { return $x + $y } say f(1,,2);` | `3`: two arguments. `f(1, 2,)` is too, and a signature may end in a comma. `f(,1,2)` doesn't compile | 8 | Refuse two commas together; one after the last argument or parameter is as perl has it |
| T138 | `my $y = 10; sub f($x = $y, $y = 2) { return "$x $y" } say f();`; `my $x = 3; sub g($x = $x) { return $x }` | `10 2` and `3`: a default is resolved before its own parameter and those after it exist, and finds the file's variable of that name. With no such variable it doesn't compile | 8 | Agree: the resolver brings each parameter into scope after its default |
| T139 | `sub a1() { return (5) + 1 }`; `my $x = return 5;`; `return 1 + return 2`; `$c and return "t";`; `sub h($x = return 7)`; `return $v or 9;`; `return;` at the top level | 6 (`return` is not a function: `say (5) + 1` is another matter); 5; 2; `t`; 7: `return` is an expression, anywhere. `return $v or 9` warns of precedence, and at the top level perl dies as it runs, `Can't return outside a subroutine` | 8 | `return` is a statement: alone or with an expression, with an `if` or `unless` modifier, inside a sub. Anything else is refused |
| T140 | `sub f() { say "hi" } my $x = f();`; a sub that ends in a `while`; `sub a4($x) { $x * 2 }`; `sub f($x) { $x * 2; return 1 }` | 1; an empty string; 8, in silence; and the last warns `Useless use of multiplication`. A value alone is a statement only where it is the sub's last, and `if ($x) { $x * 2 }` as the last is silent too | 8 | D18, and Q4 of step 8: a last statement that is an expression is the sub's value, a value alone is allowed there and nowhere else, and a sub that ends any other way has none |
| T141 | `sub f($x, $x) { ... }`; `sub f($x) { my $x = 5; ... }` | Each warns as it compiles, `"my" variable $x masks earlier declaration in same scope`, and the second `$x` wins. A parameter of a file variable's name hides it in silence | 8 | Refuse the first two (D15); agree with the third |
| T142 | `sub d($n) { return $n == 0 ? 0 : 1 + d($n - 1) } say d(98);`, `say d(99);`; `ev` and `od` calling each other, 150 deep and 250; `{ no warnings "recursion"; say d(200); }` | Nothing; `Deep recursion on subroutine "main::d"`, once, when the 100th call of `d` is open; nothing at 150, where each has 75 or 76 open, and a warning for each at 250. The pragma silences the calls written in its scope: round the first call only, the warning still comes from the call inside `d`. At the top of the file it silences all | 8 | Q1 of step 8 |

## Found by the review of step 8

`briefs/step8-review/FINDINGS.md` has each with its program. T135 has
more to it: `-t(2)` is defined, an empty string; the file test is
taken wherever a minus is hard against one letter (`!-e(3)`, `(-e(3))`,
an argument `-e(3)`, `-e (3)`), and `$q -e(3)` and `26-e(3)` don't
compile; so the refusal is the lexer's. T136 too: the file-handle
guess is made for the first word after `say` or `print` through any
number of opening brackets (`say((f (1)));` doesn't compile before
`sub f`, 22 shapes of 22), and a version string is `v`, a digit, and
then digits or underscores (`v1_0`). T28: `else elsif for foreach
unless until while` were in neither list `step8-names.py` used, and
none is a sub's name (66 of 3,455, then, not 59 of 3,448). And T132 is
not a rule to write expected output from: `"<" . ($x . "-") . ch()`
is `<a-c` where `($x . "-") . ch()` is `b-c`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T143 | `sub g($p = "d") {...} my $n = 0; say g(("a") x $n);`; `cnt(("a") x 2)`; `sub three() { return ("a") x 3 }`; `sub last2($x) { ($x) x 2 }` | `g`'s default; two arguments; three values to a list and `aaa` to a scalar: a bracketed left operand of `x` repeats a *list* in an argument, a `return` and a last statement, through `? :` and `\|\|` too (T101, which a call can now count). In a default it is scalar, `aa` | 8 | Refuse it in those three places, as T101 does for `say`, until step 10 |
| T144 | `my $g = 1; sub bump() { $g = 9; return 5 } sub f($x //= bump(), $y = 0) {...} say f(undef, $g);` | `5,9`: perl copies each argument when it reaches that parameter, and a `//=` or `\|\|=` default runs in between. `f(undef, $g + 0)` is `5,1` | 8 | Agree: a sub is handed where its arguments are, and copies each as its parameter's turn comes |
| T145 | `sub a($x, $c) { $x * 2 if $c } say a(4, 0);`; `sub c($x, $c) { $x = 7 unless $c } say c(4, 3);` | `0` and `3`: a last statement under a modifier is worth its test when the test stops it. No `Useless use` for the value alone | 8 | A last statement with a modifier has no value, as an `if` (D18); a value alone with a modifier is refused |
| T146 | `cnt((none()))`, `cnt(+none())`, `cnt((1 and none()))`, `cnt((none()), "z")` with `sub none() { return; }` | No argument each time, and `"z"` the first: list context goes down through brackets, a unary plus, and the right of `and` and `or`, as through `? :` and `\|\|`. `xor`, `!` and the left of anything are scalar | 8 | The flag is passed down through all of them, so D71's fault is reached |
| T147 | `bump(); my $x += 10; say $x;` with `sub bump() { $x++ }` after; `my $s .= "a";`, `my $d //= 10;` | `11`, `qa`, `1`: T134 for a `my` with an assigning operator | 8 | Agree, as T134 |
| T148 | `my $n; sub v($x) { $x * 2 } v($n);` | A warning, `Use of uninitialized value $x in multiplication`: a void call still works its value out | 8 | Agree: nothing is skipped under void, so the fault comes |

## Found proposing step 9

T5, T9, T13, T14, T21 and T68 are this step's from before. T5 has
more to it: a `push` in the loop makes the walk longer (`1 2 3 11
12`), a `shift` skips an element, and a new list assigned to the
array is walked from where the loop was; the same through `(@a, @b)`,
a slice, `? :`, a named element `($a[0], $a[1])`, `(@a, ())`, and
from a sub the block calls. A range is fixed when the loop starts
(`for my $i (0 .. $#a)` with a `push` inside walks the old indexes),
and its variable may be assigned in perl. T68: `my $g = (@a, 9);`
warns too. T14: `for (1, 2)` walks `$_`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T149 | `my @a = (1,2,3); say $a[0] + ($a[0] = 10) + $a[0];`; `say $a[0] + shift(@a);`; `say $a[2] + pop(@a);`; `say $a[0] + chg();` with `chg` storing 50; `say $a[1] * splice(@a, 0, 1);`; `say $a[0] + (@a = (7,8))[0];`; `f(undef, $a[1])` and `f(@a)` with a `//=` default that stores to `$a[1]`; `two($a[0], chg())` | `30`, `2`, `6`, `51`, `2`, and `7` with a warning for a value that was freed; the default's `9` both times; `50\|1`: an element as an operand or an argument is the container, read late, and one that has left the array is still read. `@a + grow()` is the count before `grow`: a count is a value at once | 9 | Q1 of step 9: an element is read where it stands, and an expression whose later part can change that array is refused |
| T150 | `my @f = @a \|\| (9);` for an array of three; `my @d = @e \|\| (1,2);` for an empty one | One element, `3`; two: the left of `\|\|` is one value, the count | 9 | Agree: an array where one value is wanted is its count |
| T151 | `my $x = @a[0,1];`; `my $s = splice(@a, 0, 2);`; `my $n = (my ($p, $q) = @a);`; `my $c = () = (4,5,6);`; `my $x = (1..3);` | The slice's last, `5`; the last removed, `5`; the count of the right side, `3` and `3`; and the last is perl's flip-flop, with a warning about `$.` | 9 | Refuse a slice, a range, `splice` and a list assignment where one value is wanted (Q3 for the assignment) |
| T152 | `my $x = pop @a + 1;`; `my $x = pop @a \|\| 0;`; `my $x = shift;` at the top level | Doesn't compile (`pop on scalar is now forbidden`); `6`; undef: `shift` alone shifts the program's arguments, and in a sub `@_` | 9 | `pop` and `shift` take brackets unless the array ends the expression, and always name an array |
| T153 | `my @a = (1); my $v = $a[1e30]; say defined($v) ? "d" : "u";` | `d`: an index too large for a whole number wraps to one that is there | 9 | Fault |
| T154 | `("a".."e")`, `("08".."11")`, `("a".."5")`, `("1".."3")`; `(1..$u)` | 5 letters; `08` to `11`, four strings; 26; and 1 to 3: a range of strings is string increment, unless both look like numbers. An undef end warns | 9 | Fault on a string or an undef for either end of a range |
| T155 | `for my $x () { say "never"; }` | Doesn't compile | 9 | Refuse an empty list after `for my $x` |
| T156 | `fill(); my @a; say scalar(@a);` with `sub fill() { push @a, 1, 2; }` after | `2`: T134 for an array. `my @a = ();` empties it | 9 | Agree: a file's array has a slot of its own, empty as the program starts, and its `my` stores nothing |

## Found by the review of step 9

`briefs/step9-review/FINDINGS.md` has each with its programs. One line
covers most of them: **perl's lists hold every container, not only an
array's elements**: a scalar variable, a whole array, a slice, `$#a`,
and the targets of an assignment; and three forms don't run left to
right.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T157 | `my @b = ($x, bump());` with `bump` making `$x` 9; `say $x, bump();`; `my ($p, $q) = ($x, bump());`; `@b = ($i, $i++);`; `@b = (@a, chg());` with `chg` storing to `$a[0]`; `for my $x (@a, chg())` | `9 5` each time; `2 1` for `$i` of 1; the stored 50 first: a variable or an array in a list is read when the list is used, through a list repeat, a list slice and `? :` too. In the `foreach` the store comes before any freeze | 9 | A later item of a list may not change a variable or an array an earlier item names: refused, by the walk |
| T158 | `$a[$i] = ($i = 2);`; `$a[bump()] = $a[0];` with `bump` storing 99; `($i, $a[$i]) = (1, 5);` | Stored at 2; 99 stored; `$a[0]` is 5: `=` works its right side's calls out, then the target's index, then reads the right side and stores; a list assignment works out every target's index before it stores anything | 9 | Agree on the order; an index of a target is a later part, to the walk |
| T159 | `$a[$i] += ($i = 2);`; `$a[0] += shift(@a);`; `$a[$#a] += pop(@a);`; `$e[5] //= push(@e, 1);` | Index 0; `2 3`, the sum gone with the element that left; `1 2`; seven elements: an assigning operator finds its element *before* its right side runs, and keeps it though it has left the array | 9 | Agree on the order; refuse a right side that can change the size of the target's array |
| T160 | `my @a; $a[5] &&= 1; say scalar(@a);`; `$e[-1] &&= 5;`; `$a[-9] += p(5);` | 6: the target is made though nothing is stored; before the start it dies, and before `p` has run | 9 | Agree: an assigning operator or a step makes its target first, and faults first |
| T161 | `for my $x ($a[5]) { }` on an empty array; `for my $x (@b[5, 6]) { }`; `f(@c[5, 6])`; `for my $x ($a[-5])` | The array is 6 long, 7, 7; and the last dies. A plain read, `//`, an element as an argument, `push`'s list and an assignment's right side make nothing | 9 | Fault: an element or a slice past either end in a `foreach`'s list, a slice past either end in a call |
| T162 | `for my $x ((@a) x 2)`, `((@a)[0, 1])`, `(@a && @b)`, `($#a)`, `(substr($s, 0, 1))`, each with a change in the block; `for my $x (@a \|\| @b)` | The change shows in every one; the last runs once, over the count 3 | 9 | The freeze is of every array named anywhere in the list; Q2's refusal of every scalar named anywhere in it |
| T163 | `say((p(10), p(20))[p(1)]);` with `p` printing; `say(($i, 5)[$i++]);` | `<1><10><20>20`; 1: a list slice works its indexes out before its list | 9 | Agree |
| T164 | `my @b = (@e)[0, 1];` for an empty `@e`; `(1, 2, 3)[5, 6]`; `f((@e)[0])` | None; two undefs; no argument: a slice of an empty list is empty, in a list | 9 | Agree |
| T165 | `splice(@a, 0, 1e30)`, `splice(@a, 1e30)` on five elements | Four removed; one: a number too large wraps (T153) | 9 | Fault: an offset and a length go by the index's rule |
| T166 | `for my $i ($lo .. $lo + 1)` with `$lo` the smallest integer; the same range as a list, and beside another item in the `foreach` | Dies, `Range iterator outside integer range`; two values; walked. The top three integers are walked, and the loop ends | 9 | Fault in a `foreach` over one range on an end below -2^63 + 513; the counter must not pass the largest integer |
| T167 | `@a[0]`, `@a[$j]` | A warning as it compiles, `Scalar value @a[0] better written as $a[0]`; not for `@a[0,]`, `@a[(0)]`, `@a[@b]`, `@a[0 .. 0]` | 9 | Refuse a slice whose index list is one item that is not an array, a slice, a range, a call or in brackets |
| T168 | `my @a = 1, 2, 3;`; `defined(@a)`; `say(1, 2)[1];`; `sub f3() { ($p, $q) = (4, 5, 6) }` to a scalar and to a list; `(1, 2) x 2 x 2` | One element and two warnings; doesn't compile; doesn't compile; 3 and two values; one value, `2222` | 9 | Refuse each: a comma after an assignment's right side, `defined` and `length` of an array, `[` after a call's own brackets, a list assignment as a sub's last statement with its value used (no value, D18), a comma list on the left of an `x` that is itself where one value is wanted |
| T169 | `for my $x (1 ? $a[5] : 0)`, `(0 \|\| $a[5])`, `(1 && $a[5])`, `(($a[5]) x 2)`, `(+$a[5])` on an array of one; and `($a[5] \|\| 0)`, `($a[5] // 1)`, `($a[5] ? 1 : 2)`, `(($a[5], 1)[0])` | The first five make the element, and the array six long; the last four make nothing | 9 | T161's fault reaches an element through a branch of `? :`, the right of `\|\|` `&&` `//`, a list repeated and a unary plus; a slice of a list is held to it too, where perl would not have made it |
| T170 | `for my $x (@a) { my $x = 5; print $x; }` | `55`, and no warning: the block is a scope inside the loop's | 9 | A `my` of the loop variable's name in the block is another variable, as it is to perl |
| T171 | `my $x = 7; for $x (1, 2) { print $x; } say $x;`; `foreach (my $k = 0; $k < 2; $k++) { print $k; }` | `127`: the variable is lent to the loop and given back; `01`: `foreach` is `for` | 9 | Refuse both: a loop over a list declares its variable, and `for` is the loop of three parts (D81) |
| T172 | `my $n = 3; for my $i (1 .. $n) { $n = 1; print $i; }` | `123`: a range's ends are fixed as the loop starts | 9 | Refused all the same, by D77's one rule (a scalar named anywhere in the list); `my $end = $n;` says it. The language is the stricter here, and nothing is WRONG either way |
| T173 | `sort { push @log, "$a$b"; $a <=> $b } (5,3,8,1,9,2,7)`; `sort { 1 } (1..5)`, `sort { -1 } (1..5)`; `sort { $r } (1, 2)` for `$r` of 0.5, 2147483648, 4294967296; `sort { $a <=> $b }` of 2^53 + 1, the Num 2^53 and 2^53 | `53 81 92 31 38 58 27 79 12 23 37 75 78 89`, every run; `5 4 3 2 1` and `1 5 3 2 4`; equal, less, equal: the block's value is cut to a whole number and to 32 bits; `9007199254740992 9007199254740993 9.00719925474099e+15` | 10 | Q1: perl's merge ported, so that every comparison is perl's. The block's value: a whole number, and a fault outside 32 bits |
| T174 | `sub f() { my @s = sort { return 5 } (3,1,2); return "@s"; }`; the same with `map` | `2 1 3`: the `return` ended the comparison; `5`: it ended the sub | 10 | Refuse `return` in a `map`, `grep` or `sort` block |
| T175 | `map { "a", $_ } @x`, `map { 1, $_ } @x`, `map { } @x`, `grep { 1, 0 } @x`; `map { $_, 1 }`, `map { 1.5, $_ }`, `map { -1, $_ }`, `map { true, $_ }`, `map {; }` | The first four don't compile: a hash, to perl's guess. The rest are blocks | 10 | Refuse a block whose first token is a string, a number or a word with a comma after it, and an empty one (D21, T54) |
| T176 | `map { if ($_ > 1) { $_ } } (1,2,3)`; `grep { ($_, 0) } (1,2,3)` | Three values, the first the empty string; none, with a warning | 10 | Refuse a block that does not end in an expression; one value in a `grep` block, by step 9's rule |
| T177 | `map { $_ } $a[5]`, `grep { 1 } $a[7]`, `map { $_ } @a[9, 10]` on an array of one; `join(",", $a[9] // 0)`, `reverse(...)`, `sort { } $a[9], 1` | 6, 8 and 11 long; `join` and `reverse` make nothing, and a `sort` whose block is `{ $a <=> $b }` (but see T188) | 10 | D80's fault for an element or a slice past the end in the list of a `map`, a `grep`, a `for` and (T188) a `sort`; not of `join` or `reverse` |
| T178 | `my $n = grep { $_ > 1 } @a; my $m = map { ($_, $_) } @a;`; `my $r = reverse("abc", "def");`; `my $s = sort { $a <=> $b } @a;` | `2 6`; `fedcba`; undef and `Useless use of sort in scalar context` | 10 | Q3: `grep` and `map` are the count; `sort` and `reverse` are refused where one value is wanted |
| T179 | `@a = sort { push @log, "$a[0]$a[1]$a[2]"; $a <=> $b } @a`; `my @b = sort { $a[0] = 0; $a <=> $b } @a`; `sort { $a++; 0 } @c`; `@a = sort { push @a, 1; $a <=> $b } @a` | `312 312 312`; `0 1 2` for both arrays; `@c` is `5 1 3`; the pushes are lost | 10 | The array is frozen while it is sorted, and `$a` and `$b` are read-only |
| T180 | `sub show() { return $_ * 2 } map { show() } (1,2)`; `sub cmpf() { return $a <=> $b } sort { cmpf() } (3,1,2)`; `for (@a) { $_ *= 2 }`, `map { $_ *= 2 } @a`, `grep { $_++ } @a`; `map { $p = 7; $_ } ($p, $q)`; `map { length } @x`, `say for 1, 2`; `map lc, @x`, `map ($_ * 2), (1,2)` | `2 4`, `1 2 3`: one global `$_`, and `$a` a package's; the array rewritten each time; `7 2`; `$_` meant; `map` of nothing, and a warning, for the last | 10 | `$_`, `$a` and `$b` are seen in the block that binds them alone, read-only; D77 for the binders; Q4 for the forms without a block and without `$_` |
| T181 | `my @r = map { push @a, 9 if @a < 6; $_ } @a;`; `for (@a) { push @a, 8 if @a < 8; print $_; }`; `push @a, 9 for @a;` | `1 2 3`, the array six long; the loop walks what was pushed; the last never ends | 10 | The freeze, for every binder. A fault test's loop ends by something the fault doesn't touch (T131) |
| T182 | `sub f(@rest, $x)`, `sub g(@r = (1,2))`; `sub g(@all) { $all[0] = 9 }`; `join(@a, 1, 2)` for an `@a` of two | Neither compiles; the caller's array is not changed; `122`: the separator is one value | 10 | A slurpy parameter is last, has no default, and is a copy; `join`'s first argument is one value |
| T183 | `my $x = f()` for an `f` that ends `return (4, 5, 6)`, `return reverse @a`, `return map { $_ } (4,5)`, `return splice(@a, 0, 2)`, `return sort { } @a`, `return 1 .. 3`, `return $c ? @a : 0`; `return ()`, `return (7)` | 6; `321`; 2; 8; undef; the empty string and a warning (the flip-flop); 3 or 0; undef; 7 | 10 | D18's fault for each shape, by the tree; `return ()` is `return;`, `return (7)` one value |
| T184 | `$n += $_ for 1, 2, 3;`, `push @b, $_ * 2 for (1,2), 3;`; `$_ = 5; for (1) { } print $_;` | 6, `2 4 6`: the modifier takes a list with no brackets; 5: `$_` is given back | 10 | `STATEMENT for LIST;`; `$_` outside a binder is refused |
| T185 | `my @r = (reverse(@a), chg());` with `chg` storing 50 to `$a[0]`; the same with `(grep { 1 } @a)`, `(sort { $a <=> $b } @a)`, `(map { $_ } @a)`; `join("-", reverse(@a), chg())` | `3 2 50 7`, `50 2 3 7`, `50 2 3 7`; `1 2 3 7` for `map`, which copies; `3-2-50-7` | 10 | D87: `grep`, `sort` and `reverse` name what their list names, for D76's walk; found by the review |
| T186 | `join($sep, chs(), 2, 3)` with `chs` setting `$sep` to `+` | `1+2+3`: the separator is read when `join` runs | 10 | The separator is the first item of `join`'s list, for D76's walk |
| T187 | `my @d = (3); $d[3] = 1; @d = sort { ($a // 0) <=> ($b // 0) } @d;`; the same for `(3, undef, undef, 1)`; into another array; under `reverse` | 2 elements; 4; 4; 4: the in-place sort drops what was never stored | 10 | Fault: an undef in an array sorted in place |
| T188 | `sort { ($a // 0) <=> ($b // 0) } @a[0 .. 3]`, `sort { 0 } $b[5]`, `sort { 1; ... } $c[5], 1` on arrays of one | 4, 6 and 6 long: a `sort` with a block makes the elements, unless the block is one of the four perl throws away (T177) | 10 | D80's fault in a `sort`'s list, whatever the block |
| T189 | `sort true, false`; `sort false, 3, 2`; `sort k(), 3, 1`; `sort(k(), 3, 1)`, `sort +k(), 3, 1` | `\|true`; `2\|3\|false`; `1 3`: `k` is the comparator; `1 3 5` for the last two | 10 | Refuse a word that is not perl's own first after `sort`; `sort` takes no brackets of its own |
| T190 | `sort { $a <=> $b } ("abc")` and `sort (undef)` through arrays of one; `sort { 1; 0 } ...` of the same; `(sort (@a), 9)`; `join(undef, "a")` | A warning for the one value; none with another block; `sort (...) interpreted as function`; a warning for the separator that is never used | 10 | A lone value is looked at, for the forms perl throws the block of; the separator is made a string always |
| T191 | `for my $i (1 .. 3) { last for 1, 2; print $i; }`; `f(1, $v, bump())` for `sub f($x, @rest)`; `for (1, 2) { my @r = map { $_ * 10 } ($_, 5); }` | `123`: `last` left the modifier's loop; `1\|9 5`: the slurpy is filled late; `10 50` and `20 50`: the list sees the outer `$_` | 10 | No `last`, `next` or `return` under a `for` modifier; a slurpy parameter is filled at its turn; a binder's list is outside its binding |
| T192 | `map { { 5 } } 1`; `for () { }`; `$n += $_ for 1 .. 3 if 1;`; `map { say $_ -1 } (5)`; a `next` and a `last` for a loop inside a `map` block; `sort { $a <=> $b or $a cmp $b }` | A hash, and a warning; two syntax errors; dies, a file handle; fine; fine | 10 | Refuse the first four; allow `last` and `next` to a loop inside the block, and a word operator in a block's last statement |
| T193 | `return 1, 2;`; `sub g(@r,)`; `my @b = reverse;`; `(5, 6, 7)[two()]` where one value is wanted, `two` giving `(1, 0)`; `sub h(@v) { my @v = (1); }` | Both returned; a comma after a slurpy compiles; the empty list; 5, the last of the slice; a warning that it masks the first | 10 | Found building 10a. Refuse each: a list after `return` is in brackets, a slurpy parameter is the last thing in a signature, `reverse` has something to reverse, and a slice by a call that gives a list is no one value |
| T194 | `my @r = grep { shift(@a); $_ + 0 } @a;` for an `@a` of three; the same with `map`; `(map { $_ + 1 } @b, 5)`; `map { say $_ } (7)`; `my $_`, `sub f($_)` | **perl 5.42 itself crashes** on the first, a segmentation fault (exit 139), and on a `grep` whose block assigns its array; the `map` gives three values and leaves the array empty, in silence; `2 3 6`: the map takes the 5 too; 1, `say`'s own value; neither compiles | 10 | Found building 10b. The freeze makes the first two a fault; no test asks perl for them (T131's kin). A block that ends in a `say` is worth `true`, as a sub is (D70). `$_` is not a name a program may declare |
| T195 | `sort +$x, $y`; `sort(@a)`; `sort { $a[0] <=> $a[1] } 5, 4` beside an `@a` of `(3, 1, 2)`; `sort { $n++; $a <=> $b } 1 .. 20`; `sort { say "run"; 0 } 7` | `1 3`: a plus makes the scalar a value; `1 2 3`; `4 5`: `$a[0]` is the array's element; 19 comparisons for a list in order; the block is not run for one value | 10 | Found building 10c. `sort` takes no brackets of its own here, though perl's does; a `+` is the way to begin its list with a scalar or a call |

## Found proposing step 11a

T34 is this step's from before, and what D90 moved here from step
16. About 420 programs were run to write the proposal; these are the
ones where the obvious build is WRONG, or takes what perl does not.
Each is in `briefs/claims.py` under its number.

| | Program | perl 5.42 prints | Step | What the language does |
|---|---|---|---|---|
| T196 | `my $x = 3; say "$x-" . ($x = 5);`, `say "$x" . "a" . ($x = 5);`, `say "a$x" . $x . ($x = 5);`; `say "$x-" . ch();` where `ch` sets `$x`; `my @l = ("$x", ch());` | `3-5`, `3a5`, `a155`; `3-c`; `3c`. **A string is made where it stands**: perl compiles it as one operation of its own, which the row of dots round it does not take in (`$x . "a" . ($x = 5)` is `5a5`). `"$x"` alone is a copy | 11a | Agree: an interpolated string is a value, worked out where it stands; it is no piece of the row it stands in (D57) and names nothing (D76) |
| T197 | `my @a = (1, 2); my $i = 0; say "$i $a[$i++] $i";`, `say "$i$a[$i = 1]";` | `1 1 1` and `12`: inside the string perl reads every piece late, as in a row of dots | 11a | Q1: an index in a string can change nothing |
| T198 | `$t .= ($u = "$x$z");`, `$t .= ($u = "a$x");`, `$t .= +($u = "@a-");`, `$t .= ($u = "$a[0]$a[1]");` | **`$u` is never assigned** (T129 again): `taz` and then `u`. Not for a string that is one variable, one array or one element and nothing else; not for `my $w`; not when more follows the bracket | 11a | D57's refusal: the right side of `.=` may not be an assignment of an interpolated string either |
| T199 | `my $x = 3; say "$x::y\|"; say "$x::\|"; say "$#a::\|";` | `\|`, `\|` and `-1\|`: a variable of the package `x`, which `use strict` does not stop; the first two warn, **the third is silent**. `"$x's"` is `3's` under `use v5.42` (the apostrophe is no separator there), and `"$x:"` is `3:` | 11a | Refuse `::` hard after a name in a string |
| T200 | `my $b = 7; say "a $ b";`, `"$ x"`, a `$` and the end of a line and `x`, `"${ x }"`, `"$ {x}"` | `a 7`, and the value of `$x` for each: blanks, and a new line, may stand between the `$` and its name. `"a @ b"`, `"@"`, `"a@"` and `"@@"` are text; `"cost $"` does not compile | 11a | A `$` or `@` is hard against its name or its brace, or it is refused |
| T201 | `my $x = 3; my @x = (7, 8, 9); say "$x[1]";`, without `@x`; `"${x}[1]"`, `"$x\[1]"`; `"@{x}[0,1]"`; `"${x[1]}"` | `8`: the element, with no guessing (perl guesses only in a pattern); a compile error without `@x`; `3[1]` twice; `7 8 9[0,1]`; `8` and a warning, `Ambiguous use` | 11a | Agree: `$x[` is an element of `@x`, which must be declared; braces end a name; refuse a subscript inside braces |
| T202 | In a string: `$x[01]`, `$x[1.9]`, `$x[1e0]`, `$x[1_0]`, `$x[$i -1]`, `$x[\"0\"]`, `$x['1']`, `$x[99999999999999999999]`, an index over two lines, a comment in one, `$x[1,2]`, `$x["0"]` | An index there is any expression, read as code: element 1 for the first three, 10 for the fourth; `$x['1']` and the backslashed quotes work; twenty nines is the **last** element; a new line and a comment are taken; `[1,2]` warns; a bare quote ends the string | 11a | Q1: a whole number or a scalar variable, on one line |
| T203 | After a name, an element or a slice: `->[0]`, `->{a}`, `->@*`, `->$*`; `{a}`; `[0]` after an element; `[0]` after a slice or `$#a` | A dereference (dies under `strict refs`), for the four arrows; `%x` is not declared; dies; a syntax error. `"$x->"`, `"$x->y"`, `"$x->(1)"`, `"$x->%*"` and `"$x->$y"` are text, and so is everything after `${x}` and `@{a}` | 11a | Refuse `{`, a second subscript, and `->` before `[`, `{`, `@` or `$`; steps 12 and 13 give them their meanings |
| T204 | `say "[@-]"; say "[@+]"; say "[@_]"; say "[@$]"; say "[@1]";`, `"a$-b"`, `"\|$\|"`, `"$("`, `"$$"`, `"$\{x}"`; `"user@example.com"`, and with `my @example` | `[]` five times, **in silence**; `a0b`, `\|0`, the group id, the process id; `$\` indexed, with a warning; a compile error (`Possible unintended interpolation`), and `user1 2.com` | 11a | T34's refusal stays for every `$` and `@` that does not begin a shape of the language's |
| T205 | Under `use utf8`: `"$xé"`, `"$x٣"`, `"$x` and a combining accent; `"$x→"`, `"$x—$x"`, `"${x}é"`; `"$x_"` | The name is `$xé`, and so on: a letter, a digit or a mark past ASCII goes on with the name, and none is declared. An arrow or a dash does not. `$x_` is the name, not `$x` | 11a | The longest name, as perl; refuse a character past ASCII hard after a name (`${x}é` says it) |
| T206 | `"@a[0]"`, `"@a[$i]"`; `"@a[0, 1]"`, `"@a[0 .. 1]"`, `"@a[1,]"`, `"@a[2 .. 0]"` | The first two warn, `Scalar value @a[0] better written as $a[0]`, as they do outside a string (T167); the rest are quiet | 11a | A slice in a string has a comma or a range |
| T207 | `my $f = false; my $s = "$f"; say $s + 1;`; `"$n"` for `1e15`, `3.0`, `0.1 + 0.2`; `"0$x" + 1` | `1` and a warning: a boolean in a string is the string `""`, a boolean no longer. `1e+15`, `3`, `0.3`: a number is as `.` makes it a string | 11a | Agree: each piece is made a string as `.` makes one, D36's fault and D40's included |
| T208 | `my $u; say "a${u}b";`, `"@a"` with an undef in it, `"$a[9]"`, `"@a[5,6]"` in an array of two | Each warns `uninitialized`; the array is no longer for the last two | 11a | D48's fault, `undef where a string is wanted`, and nothing is made |
| T209 | `for my $v ("$x", "$x-") { $x = 5; say $v; }`; `for my $v ("@a") { push @a, 3; ... }`; `for my $v ("$a[0]") { $a[0] = 9; ... }` | `3`, `3-`; `1 2`, and the push is done; `1`: the loop walks the string, a copy | 11a | A string in a loop's list freezes no array and names no scalar (D77), and D80's fault past the end is not for an element in a string (T208's is) |
| T210 | `sort { say "$a[0]$b"; $a <=> $b } @a`; `for (@a) { say "$_[0]"; }`; `map { "$_", 1 } @a`; `"${s}${q}${y}${m}${tr}"` | `$a[0]` is the array's element, as outside a string (T195); `$_[0]` is an element of `@_`; the `map` does not compile (T175: a string and a comma is a hash); a name perl has a meaning for is only a name in braces | 11a | Agree with the first; `$_[` is refused, there being no `@_`; T175's refusal already has the third |

## Found by the review of step 11a

`briefs/step11a-review/`, with the reviewer's model of the proposal's
lexing rule and the scripts that held it to perl.

| | Program | perl 5.42 prints | Step | What the language does |
|---|---|---|---|---|
| T211 | `my @a = (0 .. 20); say "$a[010]"; say "$a[-010]"; say "@a[010, 011]"; say "@a[07 .. 010]";`; `"$a[08]"`; `"$a[18446744073709551615]"` | `8`, `13`, `8 9`, `7 8`: **a leading zero is octal**, in silence (T202 had tried `01`, which is 1 both ways); does not compile; the last element: from 2^63 up an index wraps, in silence | 11a | The number in an index is the language's own whole-number literal: no leading zero (as `017` is refused outside a string), and no more than 2^63 - 1 |
| T212 | `$t .= ($u = "$x$z$x");`; `$t .= ($u = (1 ? "$x$z" : 0));`; `say "$x" -1;`; `sub f() { return "@a" }` | `$u` is not assigned in either: a string of three pieces is lost like one of two (T129's concatenation of three is kept), and behind a test perl folds; `2`: after a string an operator comes next; one value | 11a | T198's refusal has no exception for three pieces and looks through what D57's does; the string is a value to every part of the compiler that asks what a token or a node is |

## Found by the census's first run

Before step 11b was proposed, every probe of perl5-son's, Chalk's and
pvm's was compiled and run once beside perl, to see what the proposal
had to say: 5,786 programs, and eleven that ran, did not fault and
printed what perl does not. They are one trap.

| | Program | perl 5.42 prints | Step | What the language does |
|---|---|---|---|---|
| T213 | `my @a = (1); my $n = ($a[0] = 5) + ($a[0] = 7);`; `++$a[0] + ++$a[0]`; `(++$a[0]) + $a[0]++`; `($a[0] += 1) + ($a[0] += 1)` for a first element of 1; `my @l = ($a[0] = 5, $a[0] = 7);`; `($a[0] = 5) + nine()` where `nine` stores 9 | 14, 6, 5, 6; `7 7`; 10: **an assignment to an element, and `++$a[0]`, are the element itself**, read when the operator runs, as `$x = 5` is `$x` (D14). The compiler had each as the value it stored, and D76's walk did not count it as naming anything: 12, 5, 4, 5 and `5 7` | 9 | Refuse, by D76: an assignment to an element and a `++` or `--` before one name the element's array, so a later part may not change it. `($a[0] = 5) + 1` and `($a[0] = 5) + ($b[0] = 7)` are as they look |

## Found proposing step 12

T2, T7 and T63 are this step's from before. About 150 programs were
run to write the proposal; these are where the obvious build is
WRONG, or takes what perl does not. Each is in `briefs/claims.py`.

| | Program | perl 5.42 prints | Step | What the language does |
|---|---|---|---|---|
| T214 | `(true => 1, undef => 2, print => 3, q => 4, x => 5, if => 6, and => 7)`; `(f() => 1, f => 2)` with a sub `f`; a word, the end of a line and `=>`; `(1 => "a", 1.0 => "b", "1" => "c")`; `(010 => "a")`; `(a::b => 1)`; `(-a => 1)` | The keys are those words, `true` and `undef` too; `f` and `ff`: a word before `=>` is a string, whatever it is, and a call has its brackets; the word is quoted across the line; one key, `1`; the key `8`; does not compile; the key `-a` | 12 | Agree: a word before `=>` is its text (D21), over blanks, lines and comments. A number there is the number, made a string. `-word` is refused (cut already), and a leading zero is, as anywhere |
| T215 | `$h{q}`, `$h{s}`, `$h{if}`, `$h{time}`, `$h{shift}`, `$h{true}`, `$h{undef}`, `$h{(true)}`; `$h{+b}`; `$h{1.0}`, `$h{01}`, `$h{0+1}`; a key of `1e15`, `0.1+0.2`, `true`, `false`, undef | A word alone in the braces is its text: the keys `true` and `undef`, and `1` for the bracketed one; does not compile; all the key `1`; `1e+15`, `0.3`, `1`, the empty string, and a warning for the undef | 12 | Agree: one word in braces is a string, and anything else an expression, made a string as `.` makes one: D36's fault for the Num, D48's for the undef |
| T216 | Reading `$h{b}`, `$h{c} // 5`, `defined $h{d}`, `($h{e}, 1)`, a sub's argument `$h{f}`; then `$h{g} &&= 7`; then `for my $v ($h{p})`, `map { 1 } $h{q}`, `sort { 0 } $h{r}, $h{s}`, a slice among a call's arguments, a slice in a loop's list | None of the first five makes its key; `&&=` makes `g`, and stores nothing; every one of the rest makes its keys | 12 | As an array's elements (D80): a read makes nothing; an operator that reads and stores makes the element first; and in the list of a loop, a `map`, a `grep` or a `sort`, and for a slice among a call's arguments, a key that is not there is a fault |
| T217 | `for my $v (values %h) { $h{a} = 9; say $v; }`; the same over `%h`, over `$h{a}`, in a `map` over `values %h`; `for my $k (keys %h) { $h{$k} = 9; $h{z} = 1; }` | `9` each time: the loop walks the hash's own values; the loop over `keys` walks copies, and may store | 12 | D17: a hash is frozen while a loop, a `map`, a `grep` or a `sort` is over its values, the hash itself, a slice or an element of it; not over its `keys` |
| T218 | `join ",", $c{n}, inc(), $c{n}` where `inc` steps `$c{n}`; `$c{n} + inc()`; `(values(%c), chg())`; `(keys(%c), add())`; `($c{n} = 5) + ($c{n} = 7)`; `$h{$i} = ($i = "b")`; `$h{$i} .= ($i = "b")` | `1,1,1`; 2; `2 9`: an element and `values` are the hash's own, read late; 2: `keys` are copies; 14 (T213 again); the key `b`: the value, then the key, then the store; the key `a`: for `.=` the key is first | 12 | D76 for a hash: an element, a slice, the hash and its `values` name it, and a later part may not change it; `keys` names nothing. D80's orders, as an array's |
| T219 | `scalar(%h)`, `my $n = %h`, `%h ? :`, `%h + 0`, `"n" . %h`; `(%h) x 2`; `%h = (a => 1, "b")`; a sub `f(%o)` called with three arguments; `(a => 1, a => 2)` | The count of its keys, wherever one value is wanted; eight values for a hash of two; a warning, `Odd number of elements`; **dies**, `Odd name/value argument for subroutine`; the last value, one key | 12 | Agree with the count (it is what an array is there). An odd list for a hash is a fault, in an assignment and for a `%` parameter |
| T220 | `exists $h{a} + 1`; `delete $h{a} + 1`; `exists($h{a}) + 1`; `exists $h{a} and not exists $h{z}` | perl takes the sum for the argument, and dies: neither is an element; 2; fine | 12 | Refuse an operator that binds tighter than a named unary operator after `exists` or `delete` with no brackets (as T107 has it for `not`) |
| T221 | In a string: `$h{a}`, `$h{$k}`, `$h{'a b'}`, `$h{1}`, `$h{01}`, `$h{ a }`; `$h{"a"}`; `@h{'a','b'}`, `@h{a}`; `$h{a}{b}`; `%h` | The elements, `01` being the key `1` and blanks allowed; does not compile; the slice, and a warning for a slice of one; dies, a hash in a hash; `%h` is text | 12 | Q2: a key in a string is a word or a scalar variable |
| T222 | `keys`, `values` and `%h` in a list, of one hash; a key deleted and stored again; `my %g = %h` and a store to `%g` | One order for all three, whatever it is; three keys; a copy | 12 | D27: the order keys were first stored in, and a key stored again after a delete is last. A test sorts, or the oracle refuses it |

## Found by the review of step 12

`briefs/step12-review/`, with the reviewer's scripts: about 80,000
programs under perl 5.42, and 250 by hand.

| | Program | perl 5.42 prints | Step | What the language does |
|---|---|---|---|---|
| T223 | `$h{` and `true` on the next line and `}` on the one after; `$h{ true }`; `$h{false` and a comment and `}` on the next line; `$h{` and `v65 }` on the next line; an ordinary word so | The keys `1`, `true`, the empty string and `A`: **a word alone in braces is a string only when nothing but blanks stands between it and the braces, on one line**. Across a line it is the word's own meaning: a boolean, a version string; and an ordinary word does not compile | 12 | A word alone in braces is on one line with its braces, or it is refused |
| T224 | `(v66` and `=> 2` on the next line; `v67`, a comment, and `=> 3` on the next; `name` so | The keys `B` and `C`: a `v` and digits is a version string when its `=>` is not on its line. `name` is quoted across the line, as every other word is | 12 | A word and its `=>` are on one line, or it is refused: one rule, and stricter than perl for every word but these |
| T225 | `say keys %h + 1;`, `values %h . "x"`; `keys(%h) + 1`, `keys %h == 1 or values %h > 5` | The first two do not compile, `Type of arg 1 to keys must be hash or array`: `keys` and `values` are named unary operators too (T220). 2, and fine | 12 | T220's refusal for `keys` and `values` as well |
| T226 | `sub f($x, %)` called with three arguments, and with two; `sub f($x //= t(), %o)` called with `(undef, "k")`, where `t` prints | `ok 1`, and then dies: `%` alone checks the count too. `t` never runs: perl dies as the sub is entered, before any default | 12 | An odd count for a `%` parameter, named or not, is the fault for a wrong number of arguments, raised where that is |
| T227 | In a string: `$h{a}->`, `$h{a}->%*`, `$h{a}::x`, `$h{a}(1)`; `$h{a}[0]`; `$h{a}->{b}` | Text after the element for the first four; the last two die, a dereference | 12 | After a hash's element in a string: `[`, `{`, and `->` before `[ { @ $` are refused; the rest is text |
| T228 | `@h{"a", "b"} = (1);`; `@a[1, 2] = (5);` in an array of one; `@b[2, 1] = ();`; `my (%g, $x) = (p => 1, q => 2);` | `b` is made, with undef; the arrays are three long: a slice on the left stores an undef for each target the list does not reach. The hash takes everything, and `$x` is undef | 12 | Agree with the first three; a hash that is not the last target is refused, as an array is |
| T229 | `sub n() { return %h }` and `my $c = n();` | 2: the count | 12 | D18's fault: `%h` after `return` is list-shaped, as an array is |
| T230 | `my @a; my $i = 0; $a[$i = 2] = $i . "v";`; the same with `"$i$i"` on the right, with `0 \|\| $i . "v"`, with `$a[bump()]` where `bump` sets `$i`; and `$h{$i = "k"} = $i . "v"` | `2v`, `22`, `2v`, `2v`, and `k` => `kv`: perl makes one operation of the concatenation and the store, and joins the pieces after the index is worked out. `$i x 1`, `uc($i . "v")` and `"$i"` there are read first, and `($a[$i = 2]) = ($i . "v")` stores `0v` | 9, 11a, 12a | **Found by step 12a's breakages, and WRONG since step 9**: the compiler printed `0v`. Refused: the index or key of an element that is stored to may not change a variable that a concatenation, or an interpolated string of more than one piece, on the right reads, itself or through a sub (D57's kin, D104) |

## Found proposing step 13

T12, T42 and T48 to T50 are this step's from before. About 230
programs were run to write the proposal. Each row is in
`briefs/claims.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T231 | `my $r; my $x = $r->{a};`; the same with `->[0]`, `exists $r->{a}`, `delete $r->{a}`, `$r->$#*` | `$r` is a hash (an array) afterwards: a read made it | 13 | Fault: reading through undef (D107) |
| T232 | `my $r;` and `my @x = $r->@*`, `scalar($r->@*)`, `sort $r->@*`, `join(",", $r->@*)`, `if ($r->%*)`, `$$r`; against `for (...)`, `map`, `grep`, `keys`, `values`, a call's arguments, a slice, `pop` | The first six die; the rest make `$r` an array or a hash in silence | 13 | One fault for all of them (D107) |
| T233 | `exists $h{a}{b}`, `defined $h{a}{b}`, `$h{a}{b}{c}` read, `$h{y}{z} &&= 4`; `if ($h{a} && $h{a}{b})` | `$h{a}` is made by each of the first three (two hops by the third); `&&=` makes the path and the key; the last makes nothing | 13 | Fault on the read; the store makes, as perl |
| T234 | `my $x = 5; $x->[0]`; `[1]->{k}`; `my $x = ""; $x->{a} = 1`; the same with `false` | Each dies: a string as a reference under strict refs, or `Not a HASH reference` | 13 | Fault: a defined value that is not the right reference, read or stored through |
| T235 | `my $r = \@a; say $a[0], ($r->[0] = 5);`; `say $s->[0], f($s);` where `f` stores to `$s->[0]`; the same under `.` and `+`; `say $x, ($$p = 5);` | `55`; `9x`; `9x`, `10`; `55`: each element is read late, through any name | 13 | D109: one more name in every walk |
| T236 | `say $r->[0], ($r = [7, 8, 9])->[0];`; `my @b = ($r->@*, f($r));` where `f` assigns to `$r->@*` | An undefined value and a warning; `Attempt to free unreferenced scalar` | 13 | Refused by D109; no test asks perl |
| T237 | A `for` over `@a` whose block stores through `\@a`; over `$s->@*`, storing through a copy of `$s`; over `$u->@*`, assigning `$u`; over `($x)`, storing through `\$x` | The store shows in the first, second and fourth; the third goes on over the old array | 13 | The freeze is on the container; D77 with D109 for the scalar |
| T238 | `$r->[$i = 2] = $i . "v";` | `2v` | 13 | T230's rule, through a reference |
| T239 | `\$a[0]` then `shift @a`; `\$h{a}` then `delete`; `\(@b)`; `\@b[0, 1]`; `\($x, $y)` | The element lives on; a list of references to each element; the last of them | 13 | Refuse each (D110) |
| T240 | `for (1 .. 3) { my @a = ($i); push @r, \@a }`; the same with `my $x` and `\$x`; with `@o` declared outside; a sub that returns `\@a` called twice | `1,2,3`; `1,2,3`; `3,3,3`; two arrays | 13 | A `my` reached again is a new container, a cell too |
| T241 | `$r == $s`, `[] == []`, `\@a == \@a`; `$r == 0`, `$r + 0`, `"$r"`, `$r eq $s`, `$r` as a key, `$r < $s`, `-$r`, `length($r)`, `$s++` | Identity for the first three; an address for the rest, in silence, and `$s++` leaves a number | 13 | `==` and `!=` between two references; a fault anywhere else (D112) |
| T242 | `ref` of an array's, a hash's, a scalar's reference, a reference's, a number, undef; `ref $r eq "ARRAY"`; `ref $r . "x"`; `ref $r == 1` | `ARRAY`, `HASH`, `SCALAR`, `REF`, empty, empty; `y`; the empty string; a warning | 13 | A named unary operator, by D41's rules |
| T243 | As a sub's last statement: `{ $x => 1 }`, `{ lc($x) => 1 }`, `{ "$x" => 1 }`, `{a => 1}`, `{}`. As a value, after `return`, `=`, `(`, `,`, `?`, `:`, `\|\|`, `=>`, `+`: `{ lc($x) => 1 }` | A block, a block, a hash, a hash, a hash. Always a hash | 13 | D113 |
| T244 | `my @a = [1, 2, 3];`; `{a => 1, a => 2}`; `my %h = {a => 1};`; `{a => 1, "b"}` | One element; the last value; a warning; a warning | 13 | The last two are an odd count: a fault |
| T245 | `my @c = @$r; $c[1][0] = 9;`; `([0]) x 2`; `[@a]` then a store to `@a`; `$q->{self} = $q` | Shows through `$r`; one array twice; a copy; a cycle | 13 | Agree: copies are shallow, and the collector takes a cycle |
| T246 | `$$r[0]` with `my $r = \@a`; `$$r[1]` with only `@r` declared; `@$s[1]`; `@$r->[0]`; `push $r, 3` | `${$r}[0]`; does not compile; a slice; dies; does not compile | 13 | D108: nothing without braces |
| T247 | In a string: `$r->[0]$r->[1]`, `$r->[$i+1]`, `$r->@*`, `$r->$#*`, `@{$r}`, `$r ->[0]`, `$r->`, `$r->foo`, `%$r`, `email@$r`; `$r->[0]->[1]`; `$r->[0]{x`; `$$r[0]` with a scalar's reference; `@{[ ... ]}` | Elements; perl takes an expression; the array, its last index, the array; text for the next four; interpolated; a second subscript, and dies; does not compile; an element, and dies; code | 13 | D111: a chain goes on, by shapes; no code in a string |
| T248 | `my $r; $r->{a}{b}[2] = 1;`; `$$s = 5`; `$t->[0]++`; `push $u->@*, 1`; `$v->@* = (1, 2)`; `push $a[2]->@*, 1`; `$h{y}{z} //= 4`; `($o->[0], $o->[1]) = (1, 2)` | Each makes every container on the way | 13 | Agree |

## Found by the review of step 13

`briefs/step13-review/`: 315 programs. Each row is in `briefs/claims.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T249 | `my $r; for my $v ($r, $r) { say defined $v ? "d" : "u"; push $r->@*, 1 }`; `my @l = ($cfg, get());` where `get` stores `$cfg->{x}`; `($q->[0], $x) = ($q, 1);` | `u`, `d`; the hash; an array stored in itself: making a hop assigns the variable | 13 | A chain store changes its head, in every walk (D114) |
| T250 | `for my $x (@l) { $x->[0] = 1 }` over undefs; `$_->{n} = 1 for @m`; over `values %h`; `sub f($p) { $p->[0] = 1 }` handed an undef | The list's own elements become references; the caller's undef stays | 13 | Fault: a store through a read-only variable that holds undef; a parameter makes, in its copy |
| T251 | `map { $r = [7, 8, 9]; $_ * 10 } $r->@*`; `for my $x ($r->@*, 0) { $r = [7, 8, 9]; ... }`; `for my $x ($a[0][0], $a[0][1]) { $a[0] = [8, 9]; ... }` | `Attempt to free unreferenced scalar` and wrong values; `Use of freed value in iteration`, twice | 13 | D77 for every scalar a chain in the list reads through; every container along the chain frozen |
| T252 | `f()->[0] = 5` with `f` giving undef; `($r \|\| $s)->[0] = 5`; `($c ? $r : $s)->[0] = 5` | Dies; dies; makes `$r` | 13 | Only a variable or an element is made; a fault otherwise |
| T253 | In a string: `${ $r }->[0]`; `$r->$*[0]`, `$r->$*->[0]`, `$s->@*[0]`, `$s->$#*[0]` | Reads on, and dies; text after each postfix form | 13 | Refuse a subscript after either |
| T254 | `say({ $k => 1 }->{a});`; `keys %{ {} }`; `@{true}` beside `my @true` | A syntax error; `Unmatched right curly bracket`; the array `@true` | 13 | Refuse `{` first in `say(`, `print(` and a dereference's braces; refuse a word alone there |
| T255 | `my $r = g(); $r->$* = 7; my $x; say $x;` with `sub g() { return \$x }` | `7` | 13 | A file's variable has one cell from the start |
| T256 | `defined $r->@*` | Does not compile | 13 | Refuse, as `defined(@a)` |

## Found building step 13a

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T258 | `my $r = [1, 2]; my @l = map { $r = [7]; $_ } ($r->[0], $r->[1]); say "@l";` | A segmentation fault: perl crashes (T251's kin, by `map`'s own list) | 13a | Refused by D77 with D114: the block may not assign what the list reads through. No test asks perl |
| T259 | `my $r = [0]; my $t = "t"; my ($x, $z) = ("a", "b"); $t .= ($r->[0] = $x . $z); say $t, "\|", $r->[0];`; the same with `$a[0]` and `$h{k}` for the target | `tab\|ab`: the element is assigned, through a reference or not; T129's lost assignment is a variable's alone | 13a | Agree: a chain is no target T129's rule refuses (its rule for an element is stricter than perl, and stays) |
| T340 | `say {a => 1}->{a};` and `say {"a", 2}->{a};` | `1` and `2`: perl takes these braces for a hash, not the block of a file handle | 13a | Refused all the same (D113): which perl guesses is by what follows the brace, and `+{ ... }` says it |

## Found building step 13b

Each row is in `briefs/claims.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T341 | `my $q = [3]; $q->[3] = 1; $q->@* = sort { ($a // 0) <=> ($b // 0) } $q->@*;`; `@a = sort { ... } $ra->@*` with `$ra = \@a`; `$rb->@* = sort { ... } @b` with `$rb = \@b` | `u,u,1,3`, `u,u,1,3`, `u,1,2`: nothing is dropped, where `@d = sort { ... } @d` drops what was never stored (T187) | 13b | Agree: only a named array sorted into itself is sorted in place; through a reference it is a copy |
| T342 | `my @l = ($r->@*, ($r = [9])->[0]);`; `push $r->@*, ($r = [9]);`; `my @m = map { $r = [7]; $_ } @{$r};` | A segmentation fault, each: perl crashes (T251's and T258's kin) | 13b | Refused by D76 and D77 with D109: a later part, or the block, may not assign what the whole container was read through. No test asks perl |
| T343 | `say @{$r} [0];`, and `[1]` on the next line; `say %{$h}{"a"};`; `say @{$r}->[0];` | `1`, `2`, `a1`: perl reads a subscript after the braces past a blank and a line's end; the arrow dies, `Can't use an array as a reference` | 13b | Refuse a subscript or an arrow after the braces, wherever it stands (D108) |
| T344 | `my $r; push $r->@*, defined($r) ? "made" : "not";`; the same with `$s->@* = (...)` and `$t->@[0] = (...)` | `made not not`: `push` makes the array before its list is worked out; an assignment, to the whole or a slice, works its right side out first | 13b | Agree, in that order |
| T345 | `sort $r->@*`, and `sort $r ->@*` | `1,2,3` each: an arrow after the scalar is no comparator's name | 13b | `sort $r->@*` is in, the arrow hard against the variable; with a blank it stays refused, as `sort $r` is |

## Found building step 13c

Each row is in `briefs/claims.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T346 | `my $x = 1; my $r = \$x; say $$r + ($x = 5);`; `say h($$r, ($x = 5));` with `h` joining its two; `say $$r . "a" . ($x = 5);` | `10`; `55`; `5a5`: the scalar through a reference is the scalar itself, read when its operator runs, as a variable is (D14) | 13c | The obvious build reads it into a temporary, and prints `6`, `15`, `1a5`. Refused by D109: the scalar through a reference names what references reach, and a store to a scalar whose reference is taken changes it. `$x + ($$r = 5)` is `10` here too, the variable read late through its cell |
| T347 | `for my $v ($$r) { $$r = 9; say $v }`; `for my $v ($x) { $$r = 9; say $v }` with `$r = \$x`; the same with `$x = 9` in the first | `9` each: perl's loop walks the scalar itself, under whatever name it is stored to | 13c | Refused (D77 with D109): a loop over the scalar through a reference, or over a scalar whose reference is taken, may not store to a scalar a reference reaches, by name, through a reference, or in a sub it calls. A store through an element or a whole container through a reference is allowed: no element has a reference of its own (D110) |
| T348 | `my $x; my @a = (\$x); my $i = 5; ${ $a[$i = 0] } = $i . "v"; say $x;` | `0v`: T230's, through the scalar through a reference | 13c | Refused by T230's rule, the reference's head for the index |
| T349 | `my $r; ($$r, my $x) = ($r, 1); say ref $$r;` | `REF`: making the scalar assigns `$r`, which the right side's list holds itself (T249's) | 13c | Refused: the store makes what the right side has already taken |
| T350 | `my $r;` and `defined $$r`, `for my $v ($$r) { }`, `map { 1 } $$r`, `f($$r)`; against `my $v = $$r;` | The first four make `$r` a reference to a new scalar, in silence; the last dies: `Can't use an undefined value as a SCALAR reference` | 13c | One fault for all of them (D107) |

## Found building step 13d

Each row is in `briefs/claims.py` (`briefs/claims13d.py`).

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T352 | `say qq<$q->{k}>;`; `say qq<a$q->;` with `$q = "Q"` | Does not compile: the `>` of the arrow ends the string, and `{k}>` is left over; `aQ-` | 13d | Agree: the string ends where perl's ends, and what stands in it may not run past that end (refused, with step 16a's message) |
| T353 | `my $r; say "a$#{$r}b"; say ref $r;`, and `$r->$#*` | `a-1b` and `ARRAY`, in silence: a last index through undef makes the array, where `@{$r}` and `${$r}` in a string die | 13d | Fault (D107): every read through undef, in a string as outside one |
| T354 | `"$r->[0]->@x"`, `"$r->[0]->$x"`; `"$r->@[0]->[0]"`; `"$r->[1]->@*[0]"`, `"$s->$*->[0]"` | Text, then the array `@x` or the scalar `$x`; the slice read on into an element of what it gives; text after a postfix form | 13d | An arrow before `@` or `$` that is no postfix form is refused; after a slice, a postfix form or braces nothing may be subscripted (D114) |

## Found on Stevan's Mac

Each row is in `briefs/claims.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T351 | `my $r = [1]; say("a" x $r);` and `my @l = (1 .. $r);` in a fault test; against `my $x = "" x 5000000000;` and `my @l = (5000000000 .. 1);` | perl takes a reference's address for the count: on Linux about 94 trillion, and perl dies at once; on a Mac a few billion, and perl builds and prints gigabytes, which the oracle stops at 16 MB. An empty string repeated and a range that runs down are nothing, whatever the count (`0`, `0`) | 13a | No test asks perl for work the size of an address (D46, T131's kin): 1872 repeats an empty string and 1874 runs its range down. Every fault test that gives perl a reference for a number was read as if the address were 5,000,000,000: the rest cost perl nothing |

## Found proposing step 14

T11 is this step's from before. Each row is in `briefs/claims.py`
(`briefs/claims14.py`).

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T360 | `for my $i (1..3) { push @s, sub { $i } }`; the same with a C-style `for (my $i = 0; ...)`; `my $j = $i;` in the block and `sub { $j++ }`; `sub counter() { my $n = 0; return sub { ++$n } }` called twice; `my $f = sub { $x }; $x = 2;` | `1,2,3`; `3,3,3`; each closure its own `$j`; `121`; `2`: a closure has the variable, not its value, one per `my` reached | 14 | Agree (D161): a captured scalar is a cell, new each time its `my` is reached, and the closure holds the cell |
| T361 | A closure over `for my $x (@a)`, then `$a[0] = 9`; over `values %h`, then `$h{a} = 9`; over `keys %h`, then `delete $h{a}`; over `($p, $q)`, then `$p = 9`; over `@a`, then `push` and `shift` | `9`; `9`; `a`; `9`; `13`: to perl the variable is the element, and the closure sees a later store, not through `keys` | 14 | D162: the closure takes a copy, and what the loop froze stays frozen for good, so every such store is a fault; a list that names a scalar variable is refused (D166) |
| T362 | `my @s = map { sub { $_ } } @a; say defined $s[0]->() ? "def" : "undef";` | `undef`: `$_` is a global, read when the sub runs | 14 | `$_`, `$a` and `$b` are not seen inside an anonymous sub (D162) |
| T363 | `sub { 1 }` made twice in a loop, `==`; `sub { $i }` the same; `sub { $g }` with `$g` the file's, from a sub called twice; `sub { 1 }` from it | `same`; `diff`; `diff`; `same` | 14 | Agree (D161): new each time if it uses an outside variable, the file's too; otherwise one value |
| T364 | `my $c = $f->();` with `return (1,2,3)`; `$total + $step->()` where the sub adds to `$total`; `@l = ($x, $bump->())` where the sub sets `$x` | `3` (`33` with the list); `106`; `9 0` | 14 | D18's fault for the first; the second agrees (D14, `$total` read when `+` runs); the third refused (D76, which needs D163 to see it) |
| T365 | `my $f = sub { last }; for my $i (1..3) { say $i; $f->() } say "done";` | `1`, `done`, and `Exiting subroutine via last` | 14 | Refused (D165): `last` and `next` do not leave an anonymous sub |
| T366 | `my $f = sub () { 42 }; $f->(1);`; `my $f; $f->();`; `$f = [1]`; `$f = 5` | Each dies: `Too many arguments`, `Can't use an undefined value as a subroutine reference`, `Not a CODE reference`, `Can't use string ("5") as a subroutine ref` | 14 | Faults (D164): the count, `undef where a reference is wanted`, `not a reference to a sub` |
| T367 | `$d{add}->(1,2)`, `$fs[0]()`, `$d{add}(3,4)`; `$add->(1)->(2)`, `$add->(1)(2)`; `sub { 3 }->()` | `377`, `33`, `3`: the arrow may be left out after a subscript or a call through a reference | 14 | Agree |
| T368 | `\&named`, `ref` of it, `==` to another `\&named`; `__SUB__->($n - 1)` in an anonymous sub | `2CODEsame`, `120` | 14 | Agree: one value per named sub; `__SUB__` the anonymous sub's own value |
| T369 | `my sub fact($n) { ... fact($n - 1) }`; `state $n = 0` in a closure made twice | dies, `Undefined subroutine &main::fact`; `121`, one `state` per closure value | 14 | Not built (D160): refused, Later |

## Found by the review of step 14

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T257 | `sub f($n) { my @x = (1) x $n } say f(3) ? "true" : "false";`; and a sub that ends in `my ($p, $q) = (7, 8)`, `@a = (5, 6)`, `($g, $h) = (1, 2, 3)`, `my %x = (a => 1)`, `@h{"p", "q"} = (1, 2)`, `@a[0, 1] = (8, 9)`, `@a = ()`, its value wanted | `true`; the count of the right side, 3, 2, 2, 3, 2, 2, 2, 0: the compiler gave undef, and printed `false` (WRONG since step 9) | 13a | Fault: such an ending has no value, as D78 says (`f has no value`), where the value is used |
| T370 | `fn()->(arg());`; `$fs[$i]->($i = 1)`; `mk()->($x + 0), mk()->($x)` with `mk` setting `$x` | `arg`, `fn`, `called`; `one`; `15`: perl works out its arguments first, then the sub to call, and the arguments that are variables are read when the sub copies them | 14 | Agree (D166): the arguments, then what stands before the arrow, then the call; that is the last part of the call in every walk |
| T371 | `for my $x ($c ? $p : $q) { push @s, sub { $x } } $p = 9;`; an inner loop over `grep { 1 } $x` | `9`; `9`: the loop's variable is a scalar of the list through more than its name | 14 | Refused (D166): the capture, when the loop's list names any scalar variable, or reads through a reference to a scalar |
| T372 | `for my $x (@a) { push @s, sub { $x = 5 } } $s[0]->(); say "@a";` | `5 2`: a store through the closure lands in the array | 14 | Refused: a captured loop variable is read-only in every sub written in the loop (D166) |
| T373 | `my $r = \&nm->(); say ref($r);` | `SCALAR`: `\(&nm->())` | 14 | Refused (D166): `\&name` before `->`, `(`, `[` or `{`; `(\&name)->(...)` says it |
| T374 | `say mk2()();` | does not compile: `syntax error` | 14 | Refused: the arrow is left out only after a subscript, or after the brackets of a call through a reference |
| T375 | `push @s, sub { sub { $g } }` twice, `==` | `diff`: the inner sub's use of `$g` counts for the outer | 14 | Agree (D166) |
| T376 | `my $f = sub { $f->() };` | does not compile: `Global symbol "$f"` | 14 | Refused, with `my $f; $f = sub { ... };` or `__SUB__` in the message (D55, D166) |

## Found proposing step 15

T53, T65, T70 and T74 are this step's from before. About 260
programs were run to write the proposal. Each row is in
`briefs/claims.py`, where the program is `claim.pl` and its first
line is `use v5.42;`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T300 | `die;`, `die "";`, `die false;`, `die "", "";`, `my @a; die @a;`; and `die "a", @a, 1.5, true` with `@a = (1, 2)` | `Died at FILE line N.` for each of the first five; `a121.51 at FILE line N.` | 15 | Agree: the list joined with nothing between, each value as `.` makes it a string, and `Died` for an empty message |
| T301 | `die "a\nb";`; `die "x\n\n";`; `die 0;` | `a` newline `b at FILE line N.`; `x` and two newlines; `0 at FILE line N.` | 15 | Agree: ` at FILE line N.` when the message does not *end* in a newline |
| T302 | A `die` in a statement over several lines: after `//` on the next line, in a list's second line, in a `map` block's second statement and in its one statement over two lines, in an `elsif`'s and a `while`'s test, a `for`'s third part, a default, a sub called from a two-line `say`, a modifier's test | The line the innermost statement starts on, every time; a test's, the line of its `if`, `elsif` or `while`; a `for`'s parts, the `for`'s | 15 | Agree: D34's line, which the generated code already stores |
| T303 | `die("x") . "y"`; `if (die "u")`; `say 1 if die "q"`; `die ("a") . "b"`; but `(die "x") \|\| 1`, `until (die "x")` and `1 + ($u // die "undef\n")` | `Possible precedence issue with control flow operator (die)`, for the first four, and `a` from the fourth: the brackets are all of `die`'s arguments; nothing for the last three | 15 | Refuse a `die` that is tested or is the left operand of any operator, in brackets or not (D146) |
| T304 | `return` in a `try` in a sub; `next` and `last` in a `try` in a loop, with a label too; `last` in a `catch` | The sub returns; the loop goes on or ends, in silence | 15 | Agree: the `try` is closed on the way out, by the code that gives back a loop's freezes (D141) |
| T305 | A `die` in a `catch` inside a `try`; `die $e` again; `die;` alone in a `catch` | The outer `catch` has `mid: in`; the message unchanged; `Died at FILE line N.`, not perl's `...propagated`, since `$@` is empty | 15 | Agree |
| T306 | `try { my $x = 1 / 0 } catch ($e) { print "caught: $e" }` | `caught: Illegal division by zero at FILE line N.` | 15 | Fault (D13): the language's faults are not catchable |
| T307 | An uncaught `die "caf\x{e9}"`; `die "\x{263a}"`; the same with `use open`; `die "\x{fdd0}"` with `use open`; `warn "\x{263a}"` | One byte E9; `Wide character in die` and the UTF-8; the UTF-8 alone; `Unicode non-character U+FDD0`; `Wide character in warn` | 15 | Fault as `say` does: past ASCII without `use open`, and a noncharacter |
| T308 | `@b = sort { die ... if ++$n == $k; $a <=> $b } @b` caught, for every `$k` from 1 to 20; `@a = map { die ... } @a` | `@b` and `@a` as they were, every time: perl sorts in place into a buffer of its own | 15 | Agree: the runtime sorts a copy and stores it at the end |
| T309 | `$h{x} .= d()` and `$a[3] += d()` with `d` dying, caught; and `push`, a list assignment, `%h = LIST`, `splice`, `@s = LIST` with `d()` in the list | `made`, and 4; and nothing changed by the rest | 15 | Agree: D80's orders, the element made before the right side |
| T310 | `my $e = 1; try { die } catch ($e) { my $e = 2; say $e }`; `catch ($e) { $e = "c" }`; `catch ($_)` | `2`, no warning; `c`; the outer `$e` is 1 after both; `$_` does not compile | 15 | Agree: the catch's variable is a scope round its block; `$a`, `$b`, `$_` refused (D55) |
| T311 | `# line 0`; `#line 7 "a b.pl"`; `# line 100 other.pl`; `#` tab `line` tab `100`; but an indented one, `# line 100x`, `# LINE 100`, one after a statement, one in a string | `x.` with no place at all; `at a b.pl line 7.`; `at other.pl line 100.`; `line 100`; the rest are comments | 15 | Refuse (D147): a line whose first character is `#`, blanks, `line`, blanks and a digit |
| T312 | `try { die "x\n" } catch ($e) { print "[$@]" } say "[$@]";` | `[][]` | 15 | Nothing: `$@` is not in the language (D20) |
| T313 | `try { } catch ($e) { } finally { }`; `{ defer { say "d" } say "b" }` | `try/catch/finally is experimental`; does not compile | 15 | Refuse both (D144) |
| T314 | `my $r = warn "w\n"; say $r;`; `warn;`; `warn "";`; `warn "a", "b";`; `warn $u` with `$u` undef; `print STDERR`, `say STDERR` with a list | `1`; `Warning: something's wrong at FILE line N.` twice; `ab at FILE line N.`; `Use of uninitialized value $u in warn`; on stderr, in order | 15 | Agree (15b), and fault for the undef (D48) |
| T315 | `... if 1;`; `my $x = ...;`; `sub f() { ... } f();` | Do not compile; do not compile; `Unimplemented at FILE line N.` | 15 | Agree, as a statement alone (D145) |

## Found by the review of step 15

The review (an independent session, given the proposal and perl 5.42;
its report is summarised in `PLAN.md`, step 15, "What the review
found") found three ways to be WRONG and two gaps. Each row is in
`briefs/claims.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T316 | A `die` in a `while`'s or an `until`'s test, after the block has run: `while ($i < 2 \|\| die "w") { $i++; say "body"; say "more"; }` over five lines | `w at FILE line 6.`: the last statement the block ran, a nested block counting as the statement that opens it; the loop's line after a `next`, or the first time. T124's kin | 15 | Refuse a `die` or a `warn` in a `while`'s or an `until`'s test whose message is not written to end in a newline (D150) |
| T317 | A statement over several lines that begins with `(` or `@a`, or has a word alone as a hash key in it: `(` newline `$x,` newline `$y)` newline `= (1, die "b");`, `$h{k} =` newline `die "a";`, `my $v = 1 +` newline `$h{k} +` newline `die "c";` | The line after the statement's first, or its last: the line perl's lexer had reached. `%h` newline `= (1, die "c")` gives the first | 15 | Refuse a `die` or a `warn` whose message is not written to end in a newline in a statement, a test, a loop's header or a default over more than one line (D150) |
| T318 | `sub f($x,` newline `$y = die "default")`, called from a statement over two lines | `default at FILE line 3.`: the parameter's line, not the call's | 15 | Agree: a default's line is its parameter's, which the generated code stores |
| T319 | `my $s = "1e-310"; my $v = $s + 0;` (or `10 ** -400`), a `die` caught, a `say`, then an uncaught `die "x\n"` | `out`, `x`, and **exit 34**: the read of the string set errno to ERANGE, and perl exits with `$!`. A literal that underflows is read as perl compiles, and leaves 255 | 15 | Fault, at an uncaught `die` after a read of a string or a `**` underflowed (D151); D12's reason for not following `$!`, "every system call", was too narrow |
| T320 | `say STDERR ("x"), "y";` | `xy`: the brackets are not the whole list | 15 | Refuse brackets of its own after `STDERR` (15b), as T76 and T100 have it for `say` |

## Found proposing step 16

T9, T22, T23 and T79 are this step's from before. About 300 programs
were run to write the proposal, in a worktree beside steps 13 to 15.
Each row is in `briefs/claims16.py`, which `briefs/claims.py` reads.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T260 | `say qw(a b c)[1]; my @l = qw(a b) x 2;`; and `for my $x qw(a b) {...}`, `if qw(a) {...}` | `b`, `a b a b`; the last two do not compile | 16 | `qw` is a bracketed list, and brackets for nothing else (D122) |
| T261 | `q(a\(b)`, `q(a\\b\c)`; `qw(a\ b c\\d)`, `qw(a\(b c)`; `qw(a,b c)`, `qw(a #b c)` | `a(b`, `a\b\c`; `a\` `b` `c\d`, `a(b` `c`; the last two warn | 16 | A backslash in a `qw` is refused, and a comma and a `#` (D121) |
| T262 | `print <<'EOT';` with `a\\b\'c` in the body | `a\\b\'c`, every backslash kept, where `'a\\b\'c'` is `a\b'c` | 16 | Agree: a single-quoted heredoc is every character as it is (D123) |
| T263 | `print <<~EOT;` with a body line indented less than the terminator, or by a tab where the terminator has blanks | Dies as it compiles: `Indentation on line 2 of here-doc doesn't match delimiter` | 16 | Refuse (D123) |
| T264 | `say <<EOT . "a⏎b";`, and `say "a⏎b" . <<EOT;`, a string across a line on the heredoc's line | The first does not compile; the second takes the body after the string's last line | 16 | Refuse anything on a heredoc's line that goes on past the end of it (D123) |
| T265 | `sprintf("%d", 1e30)`, `sprintf("%d", 9.3e18)`, `sprintf("%x", 1e30)`, `sprintf("%d", 1.5e19)` | `-1`, `-9146744073709551616`, `ffffffffffffffff`, `-3446744073709551616`: the machine's conversion of a double past the Ints | 16 | Fault outside the Ints, and for the unsigned conversions outside -2^63 to 2^64 (D127) |
| T266 | `sprintf("%x", -1)`, `%o`, `%u` | `ffffffffffffffff`, `1777777777777777777777`, `18446744073709551615` | 16 | Agree: a negative Int as its 64 bits (D127) |
| T267 | `my $x = 0.0; sprintf("%g", -$x)`, and with `$x = 0` | `-0`, then `0` (T79) | 16 | Fault on a negative zero to `%e`, `%f`, `%g` (D127) |
| T268 | `sprintf("%05s", "ab")` | `000ab`, which C's printf leaves undefined | 16 | Agree, padding strings by hand |
| T269 | `sprintf("%3s", "é")`, `sprintf("%.1s", "éa")` | `  é`, `é`: width and precision in characters | 16 | Agree |
| T270 | `sprintf("%s-%s", "a")`, `sprintf("%s", "a", "b")`, `sprintf("%y")`, `sprintf("abc%")`; `printf` the same | `a-`, `a`, `%y`, `abc%`, each with a warning | 16 | Fault on the count (D126); refuse a bad conversion (D125) |
| T271 | `sprintf("%99999999999d", 1)` | perl runs out of memory as it compiles | 16 | Refuse a width or precision of 2^31 or more (D125) |
| T272 | `my $s = 1e15; chomp($s); say $s + 1;`; `chomp` of `"ab\r\n"`; `chop` of 1.5 | `1000000000000001`; `ab\r`; `1.`. (Proposed as "the string `1e+15` added as a float": wrong, T279) | 16 | `chop` makes its variable a string as `.` does; `chomp` leaves a number (D131) |
| T273 | `printf ("%s\n", "a");` with one blank | `a`, and no warning | 16 | Agree: T76's look along the line, for every statement word |
| T274 | `my @a = ("%s-%s", 2, 3); say sprintf(@a);` (T22), `sprintf($f, 3)` | `3`: the count of `@a` is the format; `3` | 16 | Refuse a format that is not a literal (D124) |
| T275 | `sprintf("%.0f", 0.5)`, 1.5, 2.5, -0.5; `%.2f` of 2.675 and 1.005 | `0`, `2`, `2`, `-0`; `2.67`, `1.00`: C's rounding of the double | 16 | Agree, through C's `snprintf` |
| T276 | `sprintf("%vd", "1.22.333")`, `sprintf("%2\$s %1\$s", ...)`, `sprintf("%n", 1)` | a version format, arguments by number, and a write to a read-only value | 16 | Refuse each (D125) |
| T277 | `sprintf("%3c", 0xE9)`, `sprintf("%3c", 0x100)`, `sprintf("%3c", 0x263A)`, `sprintf("%c%3c", 0x263A, 0xE9)` | `  é`, ` Ā`, `☺`, `☺ é`: a wide character padded by its bytes, and a Latin-1 one too once the string is wide | 16 | Refuse a width on `%c` (D125) |

## Found by the review of step 16

A reader who did not write the proposal, given it and perl
(`briefs/step16-review/FINDINGS.md`). Each row is in
`briefs/claims16.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T278 | `my $x = "X"; my @x = ("Y"); say qq[$x\[0\]];`, against `"$x\[0\]"`; `qq{$x\{a\}}` | `Y`, the element, against `X[0]`; `H` | 16 | Refuse a backslash before a bracket of a `qq`'s own delimiter (D131) |
| T279 | `my $x = 1/3; chomp $x; say $x * 3;`; `0.1 + 0.2` chomped, `- 0.3` | `1`; `5.55111512312578e-17`: `chomp` leaves a number | 16 | Agree: `chomp` changes a Str alone (D131) |
| T280 | `sprintf("%.0f", 0.5000000000000001)`, and the negative; with a width or a flag | `0`, `-0`, where C prints `1` and `-1`; C's answer with a width or a flag | 16 | Agree: perl's own rounding for a bare `%.0f` (D131) |
| T281 | `rindex("abc", "a", -1)`, `rindex("abc", "", -1)`; near 2^63 | `-1`, `0`; near 2^63 the answer turns on whether the string is UTF-8 inside | 16 | Agree, and fault where the position and the length pass 2^63 - 1 (D131) |
| T282 | `sprintf("%g", "-0")`, `"-0.0"`, `"-0e0"`; and after `"-0" + 0` | `-0`; after the sum, `0` | 16 | Fault: a minus and a zero, in a string, under `%e`, `%f`, `%g` (D131) |
| T283 | `sprintf("%*s|%.*f", -4, "a", -2, 1.25)`; `sprintf("%*d", 4294967297, 1)`; `sprintf("%*d", 2**62, 1)` | `a   |1.250000`; a string of 4294967297; `Integer overflow in format string` | 16 | Agree within 2^31 - 1, fault outside (D131) |
| T284 | `my @a = (<<A,⏎"x");⏎body⏎A` | Does not compile: `"x");` is in the body | 16 | The same: the body is the lines after the heredoc's own line, and the rest is refused |

## Found proposing step 17

Run 2026-11-27 under perl 5.42.0 with `use experimental 'class'`, and
T420 and T421 under the roles perl (D181, D186): about 150 programs.
Each row is in `briefs/claims17.py`. Numbered from T400, so that step
14, proposed beside this one, keeps the numbers after T354.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T400 | `class A { field $a = do { say "A.field" }; ADJUST { say "A.adjust" } } class B :isa(A) { ...the same for B... } B->new;` | `A.field B.field A.adjust B.adjust`: every field of every class, the parent's first, and only then every `ADJUST`, the parent's first | 17a | Agree: construction is two passes, not one class after another |
| T401 | A field's default that names `$self`, or an `ADJUST` before the field it reads | Compile errors: `Global symbol "$self"`, `Global symbol "$y"`; a default may read the fields above it | 17a | Refuse, as perl does |
| T402 | `P->new("x")`; `P->new({ x => 2 })` | `Odd number of arguments passed to "P" constructor`, a warning, and the object is made with `x` undef; the hash reference dies with its address in the message | 17a | Fault: an odd count of arguments to `new` (D15) |
| T403 | `P->new(x => 1, x => 2)->x` | `2`, in silence | 17a | Agree: the last one given |
| T404 | `P->new(x => 1, y => 2)`; `P->new` with a required `:param` missing | `Unrecognised parameters for "P" constructor: y`, `Required parameter 'x' is missing for "P" constructor`: dies, which a `try` catches, and the unknown ones are listed in hash order | 17a | Fault (D19): neither is caught, and the message is the language's |
| T405 | `my $o = P->new(n => 1); say $o->m(($o = P->new(n => 2)) ? "x" : "y");` | `2:x`: a variable invocant is read when the call is made, after the arguments; `inv()->m(arg())` runs `inv` first | 17a | Agree (D14): the invocant is an operand like any other |
| T406 | `class A { method v { return (1, 2, 3) } } class B { method v { return 7 } }`, `my $s = $o->v` for each | `3`, `7`: which method runs is known as the program runs, and so is whether it gives a list | 17a | D18 by the method's name, over every class (Q3) |
| T407 | `sub P() { "sub" } class P { method m { 3 } } say P->new->m;` | `Can't locate object method "new" via package "sub"`: the sub is called, and its value is the class | 17a | Refuse a sub and a class of one name |
| T408 | `say Q->new->inc; class Q { my $c = 10; method inc { ++$c } }` | `1`, where `11` after the class: a class's block runs where it stands, and a `my` in it is undef until then; an `ADJUST` or a field's default that reads one sees undef | 17a | Refuse anything but a declaration in a class's block (Q2) |
| T409 | `method m` twice; `method x` beside `field $x :reader`; `method new`; `class P` twice; `package P` after `class P` | The first three warn `Method m redefined` (and `new` is gone); the fourth dies; the fifth adds to the class in silence | 17a | Refuse each |
| T410 | `class B :isa(A) { } class A { }` | `Can't locate A.pm`: a parent not declared above is a module to load | 17a | Refuse (D20) |
| T411 | `P->m` for a `method m`; `sub make($class, $v) { $class->new(...) }` in a class, called as `P->make(3)` and on an object; `P::m($obj)`; a field in a `sub` | `Cannot invoke method "m" on a non-instance`; the `sub` runs with the class name or the object, and `new` takes either; the method runs as a function, and dies for another class's object; `Field $x is not accessible outside a method` | 17a | A `sub` in a class is refused at 17a, and a method called by its full name (Q2) |
| T412 | `for my $v (@a) { push @a, 9 if $v == 1; ... }` in a method, `@a` a field | `1 2 3 9`: the loop sees what was pushed | 17a | Fault (D17): a field is a container, frozen while a loop is over it |
| T413 | `method m { $self = 1; ... }` | Runs: `$self` is a variable | 17a | Refuse: `$self` is read-only, as a loop's variable is |
| T414 | `"$p"`, `$p + 0`, `%h = ($p => 1)`; `die E->new` uncaught | `P=OBJECT(0x...)`, the address as a number, the address as a key; the address on stderr | 17a | Fault (D112), as for every reference; caught, the object is itself (D142) |
| T415 | `P->new isa Object`; `class Object { }`, `class Class { }`, `class Role { }` | `0`; all three declared: they are names like any other to perl | 17a | Refuse the three names in a program (D182 holds them) |
| T416 | `$p->isa("P")`, `$p->can("isa")`, `$p->DOES("P")`; `method isa` of a class's own; `method DESTROY` | `1`, a code reference, `1`: every object has `UNIVERSAL`'s methods; the class's own `isa` wins; `DESTROY` runs as the object goes | 17a | Refuse a call of `isa`, `can`, `DOES` or `VERSION` as a method, and a method of those names or `DESTROY`, `AUTOLOAD`, `import`, `unimport`, `new` (D19) |
| T417 | `$self->next::method()` | `Can't locate object method "method" via package "next"` | 17a | Refuse; `SUPER::` says it |
| T418 | `field @a :reader`, then `my $n = $p->a;` | `3`: a reader of an array or a hash is its count where one value is wanted | 17a | D18: a reader of an array or a hash is list-shaped, and faults there |
| T419 | `method m;` in a class of perl 5.42's, then `$p->m` | Accepted in silence; the call dies `Undefined subroutine &P::m` | 17a, 17b | Refuse at 17a; in a role at 17b it is a required method |
| T420 | `role R { field ...; ADJUST { say "R.adjust" } } class C :does(R) { field ...; ADJUST { say "C.adjust" } }` (the roles perl) | `R.field C.field C.adjust R.adjust`: a role's fields before the class's, and its `ADJUST` after | 17b | Agree, by the roles perl |
| T421 | `role R { sub helper { "h" } method m { helper() } }` (the roles perl) | `m` works, and `C->can("helper")` is false: a `sub` of a role's is not composed | 17b | Refuse a `sub` in a role, as in a class (Q2) |

## Found by the review of step 17

A reader who did not write the proposal, given it and perl
(`briefs/step17-review/FINDINGS.md`, whose number each row gives).
Every program is kept there and is a row of `briefs/claims17.py`
(`R17-...`). D178 answers each.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T422 | `sub helper($n) { "h$n" } class P { method m { helper(1) } }`; in a field's default too; `sub v` beside `method v`, `v()` in a method (1) | `Undefined subroutine &P::helper`: a class is a package, and a call by name is the package's; `Cannot invoke method "v" on a non-instance`; `main::helper(1)` works | 17a | Refuse a bare call of a program's sub in a class; take `main::NAME(...)` in (D178) |
| T423 | `method floor`, `method ceil` and the eleven other names `use v5.42` imports; `method END`, `BEGIN`, `INIT`, `CHECK`, `UNITCHECK` (2) | `Prototype mismatch`, `Subroutine floor redefined`, and the method is never installed; the special names are blocks | 17a | Refuse both lists as a method's name (D178) |
| T424 | `my method say { ... }`, then `say "x"` below it; `$self->&b()` above `my method b`; `->&b` of a public `b` in a subclass (3) | The builtin is the lexical method from its declaration on; `Undefined subroutine &P::b` above it; `->&` calls without dispatch: `P.b` | 17a | Refuse a `my method` of a perl word, `->&` before its `my method` or of anything else or on anything but `$self`, and a `my method` beside a method of one name (D178) |
| T425 | `class Q { ... } class P { method Q { ... } method mk { Q->new->m } }`; `method B` in `A` beside `class A::B` (4) | `Cannot invoke method "Q" on a non-instance`: a method of the class's name hides the class, by the order they are written | 17a | Refuse a method, reader, writer or `my method` named as a class is, and a method `N` of `C` beside a class `C::N` (D178) |
| T426 | `class v65 { ... }` after `class A`; `class Carp`, `class UNIVERSAL`, `class main`, `class length` (5) | `A`: `v65` is the string `A`; `Carp` dies, `UNIVERSAL` gives every object its methods, `main`'s methods are the program's subs, `length` does not compile | 17a | Every part of a class's name begins with a capital letter, and is no package perl has loaded by the end of the preamble nor one of perl's own names (D178) |
| T427 | `my $v = "old"; class P { field $a = ($v = "new"); field $x :param :reader; } say P->new(x => $v)->x;` (6) | `new`: `new`'s keys are read at the call, each value at its field's turn, after the defaults above it, the parent's too | 17a | Agree: `new` is handed places and copies each at its field's turn; D76 counts the defaults above a `:param` as a later part (D178) |
| T428 | `my $log = "a"; class P { ADJUST { $log .= "b" } method v { "c" } } say $log . "-" . P->new->v;`; a writer in a row of dots (7) | `ab-c`; `b-Pb`: `new` runs the defaults and `ADJUST`s, a writer stores | 17a | The walks see `new` as a call of every default and `ADJUST` of the class and its parents (of every class below, for `__CLASS__->new`), a reader as a read and a writer as a store (D178) |
| T429 | `$a[0]->m(($a[0] = P->new(n => 2)) ? "x" : "y")`; a chain, `$h{k}`, `$$r` (8) | `2:x`: the invocant in every shape is read at the call | 17a | The invocant is the call's first argument, for D14 and every walk (D178) |
| T430 | `my $x = "file"; class P { method m { $x } field $x = "field"; method n { $x } }`; `method m($self)`, `my $self`, `field $self` (9) | `file field`: a field is seen from its declaration on; `$self` may be declared over in silence | 17a | Agree on the order; refuse `$self` as a parameter, a `my` or a field, and a `my` or a parameter of a field's name (D178) |
| T431 | `class C :isa(B) { }`, `B`'s method calling `$self->SUPER::k()`, on a `C` (10) | `A`: `SUPER` is the parent of the class the method is written in, not of the object's | 17a | Agree, resolved as the program compiles; only on `$self`; no `SUPER::new`, no other `->NAME::NAME` (D178) |
| T432 | `method r { \$x }` of a scalar field, twice; `\$self`; `ref \$o` (11) | The same reference each time; `$self` itself; `REF` | 17a | A scalar field is a cell from construction; refuse `\$self`; agree on `REF` (D178) |
| T433 | In a role, `$self->SUPER::m()` and `helper()` (the roles perl) (12) | `... via package "R"`, `Undefined subroutine &R::helper` | 17b | Refuse `SUPER::` in a role, and T422's rule there (D178) |
| T434 | `:param (y)`, `:param( y)`, `:param(  )`, `:reader :reader(q)`, `: param` (13) | A syntax error; `y`; the empty name; two readers; `:param` | 17a | Refuse a blank before or in an attribute's brackets, empty brackets, an attribute twice (D178) |
| T435 | A missing `:param` below a default that prints; an unknown name with `ADJUST`s (14) | perl dies at the field's turn, and after every `ADJUST`: what ran first has printed | 17a | Fault before anything of the construction runs (D178) |
| T436 | `field $y :param` on one line, `= die "no y";` on the next (15) | `no y at ... line 4.`, the field's first line | 17a | A field's declaration is a statement to D150 (D178) |
| T437 | `grep { $self->drop } @a`, `drop` shifting the field `@a` (17) | perl dies of a segmentation fault | 17a | No test asks perl for it (T194's kin) |

## Found building step 17a

Each row is in `briefs/claims17.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T440 | `no warnings 'recursion'; class N { field $d :param; field $kid = $d < 100000 ? N->new(d => $d + 1) : undef; } N->new(d => 0);` | Nothing: perl 5.42 dies of a segmentation fault somewhere past 10,000 deep on an 8 MB stack (10,000 finishes, `17a-nested-10000`), as T194's `grep` does | 17a | The language faults first, `recursion too deep` (D68), at about 2,000 deep; the fault test of nested construction goes to 4,000, which perl finishes |
| T441 | `say $o isa A - 1;`, and `$o isa A < 2`, `2 ge $o isa A` (17) | perl compiles none: `Bareword "A" not allowed` for what binds tighter than `isa`, which takes the name; a syntax error for a comparison of the row below on either side (T52). The build read each from the left and printed `0` | 17a | Refuse an operator of those rows after `isa NAME`, and an unbracketed `isa` on the right of such a comparison (4219 to 4221). Found finishing the step, after the build's commit |

### Found by the independent review of step 17a

A reader who did not build the step, with a differential driver of its
own (`briefs/step17a-review/`, README there): 18,548 programs
beside perl. Each row is in `briefs/claims17.py`; D300 to D304 answer
them, the reviewer's defaults. T733, T735 and T736 are not classes' at
all: they were found from inside a method, and had stood since steps 13a,
8 and 13a.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T730 | `class D { my method down($n) { $n == 0 ? 0 : 1 + $self->&down($n - 1) } method go($n) { $self->&down($n) } } say D->new->go(2);`, and the call in a sub with no name written in the my method | `Undefined subroutine &D::down called`: perl 5.42 does not see a `my method` in its own body, where a `my sub` is seen in its; `go(0)` runs, since the call is looked up when it is made. The build ran it, and printed `2` | 17a | Refuse `->&NAME` in the my method NAME itself, as above its declaration (D300) |
| T731 | `class A { method hook { } } my @l = $o->hook;`, and `$o->hook(1, 2)`, and `my method hook { }` | `1` value, the object; `3`, the object and both arguments: an empty method with no signature leaves what it was handed where a list is wanted. Where one value is wanted it is undef, and `method hook() { }`, `method hook(@r) { }` and `method hook { return }` give nothing, as `sub hook { }` does. The build gave nothing | 17a | Fault, where a list is wanted: `A->hook is an empty method with no signature, called where a list is wanted` (D301); called for nothing or for one value it runs |
| T732 | `class A { method _ { 1 } } say A->new->_;`, `method SIG`, `:reader(_)`, `:writer(_)`; `my method _` | `Can't locate object method "_" via package "A"` when the call is made: perl keeps `_` and `SIG` in `main` whatever the package, as it does `STDIN` and `ENV` (`main->can('_')` is true); `my method _` it does not compile. The build called the method | 17a | Refuse the two names for a method, a reader and a writer (D300) |
| T733 | `my $x = 'x'; my $r = [$x, ($x = 'y')]; say $r->[0];`; `[$x, bump()]`, `{ p => $x, q => bump() }`, `[@a, bump()]`, `[$x, $self->bump]` | `y`; `x!`: the items of `[ ]` and `{ }` are the variables themselves until the container is made, after every item is worked out, as a list's are. The build copied each where it stood, and printed `x` | 13a | D76 holds for the items of `[ ]` and `{ }` as for a list's: refused (D302) |
| T734 | `class A { } sub A::f() { return 1 } say 'ok';` | `ok`: a sub of another package. The compiler wrote C that did not compile, and stopped as if it had failed itself | 8 | Refuse a sub with `::` in its name (D300) |
| T735 | `my $v = 'old'; sub ch() { $v = 'new'; 1 } sub two($p, $q) { "$p$q" } say two(substr($v, 0, 2), ch());`; through a method, `new` (read at its field's turn), a reference, `? :`, `\|\|`; `for my $x (substr($v, 0, 2), ch())`, `map` and `grep` the same, and `grep` handing it on; `sprintf('%s%s', substr($v, 0, 2), ch())`, `printf` | `ne1`: `substr` of two or three arguments is a place to perl wherever it may be assigned to, the piece of the string itself, read when the piece is. In a plain list, `join`, `print`, `push`, `[ ]`, `sort` and `reverse` it is a value, `ol`. The build read it where it stood everywhere | 8, 9b, 10b, 16b | Refuse: `substr` names its string for D76 wherever a scalar variable is named, and among a call's arguments (D303); stricter than perl in a plain list |
| T736 | `say $h{{ $x => 1 }->{k}};`; `sort(({ $x => 1 }->{k}), 'b')`, `say(({ $x => 1 }->{k}))`, `print((`, however many brackets | A syntax error, `near "{{ "`, `near "sort(({ "`: perl guesses between a block and a new hash for a brace first in a hash's key, and first in the brackets hard after `sort`, `say`, `print` and `printf`, and takes a hash only when a word or a string and a comma begin it (`$h{{ k => 1 }->{k}}` runs). The build took a hash every time | 13a | Refuse a brace there unless perl's guess makes it a hash: `}` next, or a word, a whole number or a string and `=>` or a comma; `+{ ... }` says it (D304) |

## Found by the fuzzer

A differential fuzzer across the features (`briefs/fuzz/`, README
there): generated programs, each compiled, run and held to perl. Each
row is a program in `briefs/claimsfuzz.py`; D245 to D247 answer them.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T600 | `sub a() { say "a"; 0 } sub b() { say "b"; 3 } sub f() { return (a() .. b()); } f(); say "end";`; `my $n = 2; sub f() { return (0 .. $n); } f();`; `return (LIST) x 2`, `return reverse(@a)` with an undef in `@a`, each in a call for nothing | `a` `end`: in a call for nothing the range is a flip-flop, which works out its left end and stops at a false one; `Use of uninitialized value $. in range (or flip)` for a constant end; `in repeat (x)` and an undef in `reverse`, which work on one value. The language printed `a` `b` `end`, and was silent | fuzz | A fault as the sub gives it back (D245; 5701 to 5703) |
| T601 | `sub f() { return sort { say "cmp"; $a <=> $b } (2, 1); } f(); say "end";`, and the sort as a last statement, in a branch of `? :`, on the right of `\|\|`, as an item of a list, behind a unary plus, in a sub with no name; `return (g(), 1)` with `g` giving that sort | `end`: a sort in a call for nothing returns at once, its list worked out and its block never run. The language printed `cmp` `end` | fuzz | Agree: the list, not the sort (D245; 5700) |
| T602 | `my $v; sub f() { $v = undef; return "k" } $v->{f()} = 5;`; `my $v = [1, 2]; sub f() { $v = [7, 8]; return 0 } say $v->[f()];`; `say $v->[($v = [7, 8]) ? 0 : 1];`; `$a[0][f()]` with `f` assigning `@a`; `$r->[0][f()]` with `f` storing `$r->[0]` | `Modification of a read-only value attempted`; an empty line and `Use of uninitialized value in say`: perl takes the container, the index frees it, and perl reads or stores what is gone. The language printed `undef` (it had made the hash and stored in it), `1` (the old array, which it kept) | fuzz | Refused (D246; 5720 to 5731, 5704 what stays in) |
| T603 | `my $v = 1; my @l = ($v ? (7) x 1 : 0); say scalar(@l), " @l";`; `$v && (7) x 1`; `$z \|\| (7, 8) x 1`; `(7) x 0x1`, `(7) x (2 - 1)`; `for my $x ($v ? (7) x 1 : 0)` | `70 ` (garbage), and out of memory for the loop: perl 5.42 folds the repeat by 1 away and a jump past it lands on the wrong op. The language printed `1 7` | fuzz | Refused (D247; 5732 to 5739, 5705 what stays in) |
| T780 | `my $x = 3; my $r = [($x //= 1), ($x = 5)]; say "@{$r}";`; `my $r = {a => $x, b => ($x = 5)}; say $r->{a};`; `my $s = [$y, f()];` with `f` assigning `$y` | `5 5`, `5`, `7`: `[ ]` and `{ }` copy their items when the last is worked out, so a variable among them is read late, as in a list. The language printed `3 5`, `3`, `2`: D76's walk was not run over their items. Found by the second fuzzer's first run, seed 3000017 | fuzz, D76 | Refused (D320; 7400 to 7402, 7403 what stays in) |
| T781 | `class A { method add { } } my $o = A->new; say("each ", $o->add);`, and `my @l = $o->add;` | `each A=OBJECT(0x...)`, and a list of the object: perl's method with no signature unpacks `$self` as its first statement, which an empty body gives back. Where one value is wanted, undef. The language printed `each `. Found by the fuzzer, seed 4001046 | fuzz, 17a | A fault where a list is wanted (D321; 7404, 7405 what stays in) |

## Found proposing step 16d, and what the census's reading asked for

Found writing `PLAN.md`, step 16, "What the census's reading asked for"
and "16d" (2026-11-27, in the worktree `step-16d`). Each row is in
`briefs/claims16d.py`, which `briefs/claims.py` reads, but T663's hang,
which no claim can run.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T660 | `my @a = (1, 2, 3); $#a = -2; say scalar @a;` | `0`, in silence: anything below -1 empties the array | 16 census | A fault below -1 (D251) |
| T661 | `my @a = (1, 2, 3); undef @a[0, 1]; say "@a";` | `1  3`, and a warning: only the slice's last element is made undef | 16 census | `undef` of a slice refused (D252) |
| T662 | `L: do { last L } while ($i < 5);` | Compiles, and dies as it runs: `Label not found for "last L"` | 16 census | No label on `do { } while` (D253, D61) |
| T663 | `do { $i++ } while (die "x\n");` | Runs for ever, and never the block; `until (die ...)` dies once | 16 census | A `die` in the test of `do { } while` refused (D253) |
| T664 | `uc "\x{345}\x{345}"`; `uc "\x{345}x\x{345}"` | One U+0399 for the two together; two apart | 16d | A fault for two together; the rest by the table (D257) |
| T665 | `say "a",\n __LINE__;` | `a2`: the token's own line, where a `die` names the statement's | 16d | `__LINE__` is its token's line (D255) |
| T666 | `say 1;\n=cut\nsay 2;\n=cut\nsay 3;` | `1`, `3`: `=cut` alone begins POD | 16d | As perl (D255) |
| T667 | `=pod`, `# line 200 "x"`, `=cut`, then `die "here";` | `here at x line 202.`: a line directive in POD counts | 16d | Refused in POD as outside it (D255, D147) |
| T668 | `for my $i (0 .. $#a) { push @a, 9; shift @a; @a = (); }` and kin | The loop runs as often as the array was long as it began: a range's ends are worked out once | 16 census | A loop over one range freezes nothing its ends name (D259) |
| T669 | `my $n = 3; for my $i (1 .. $n) { push @s, sub { $i } } $n = 9;` | `1,2,3`: each sub its own number, never `$n` | 16 census | D166's refusal does not hold for a lone range (D259) |
| T670 | `my ($p) = (0) or die "e\n"; say "here";` | `here`: the list assignment's count is tested | 16 census | `or die` after a list assignment refused (D260) |
| T671 | `sort(l("cab"))`, `sort(l ("cab"))` | `abc`, then `cab`: with a blank, `l` is a sub to compare by | 16 census | A word first in `sort(...)` refused as after a bare `sort` (D262) |
| T672 | `for ("abc") { my @e; say scalar reverse(@e) }` | `cba`: `scalar reverse` of an empty list reverses `$_` | 16d | A fault for an empty list (D258) |

### Found by the independent review of step 16d

Found by a second reader with a differential driver of its own
(2026-11-28, `briefs/step16d-review/README.md`, "The independent
review"; the driver and its cases are `briefs/step16d-review/reader/`).
Each was a program the compiler took and perl answered otherwise. Each
row is in `briefs/claims16d.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T673 | `say 1;`, then a line `=_x`, `say 2;`, `=cut`, `say 3;` | Does not compile: `syntax error ... near "="`. POD begins with `=` and a letter, and `_` is none | 16d | `=` and a letter of ASCII alone begins POD (D255) |
| T674 | `do { $i++ }`, then `=pod`, `=cut`, then `until ($i);`; the same after the block of a `map`, `grep` or `sort`, and after a `;` in a `for`'s brackets | Does not compile: after such a block perl looks for an operator or a list, and in a `for`'s brackets for an expression, never for a statement | 16d | No statement may begin there: POD and `__END__` refused (D255) |
| T675 | `uc("\x{345}\x{301}")`; `uc("\x{345}\x{301}\x{345}")`; `uc("a\x{345}\x{300}")` | U+0301 U+0399; U+0301 U+0399, one iota for the two; `A`, U+0300, U+0399: `uc` moves a U+0345 past every mark after it (2,501 characters, perl's `\p{M}`) | 16d | A fault for a U+0345 before a mark (D257, amended) |
| T676 | `my @a = (1, 2); $#a = 0 or die "e\n";`; `$#a = -1 and die "e\n";` | Warns `Found = in conditional, should be ==` and dies; the second dies, -1 being true, where the compiler had it false | 16 census | `or` and `and` after `$#a = N` refused (D251, D260) |
| T677 | `my $e = ""; say "\U\u$e\Eabc"; say "\L\l$e\EABC"; say "\U\u\Eabc";` | `abc`, `ABC`, `ABC`: a `\u` or `\l` first in a run ends with the run, but for `\L\u` and `\U\l`, which perl swaps; and one with nothing after it before `\E` is perl's own answer | 16d | In the run and ending with it, but those two; `\E` hard after it refused (D256, amended) |

## Found proposing and building step 22

Each is a row of `briefs/claims22.py`, by its number; T487 and T488
were found building it, T489 by its review (`briefs/step22-review/`).
D200 to D208 answer them.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T470 | `say int(1e17); say int(9.3e18); say int(-9223372036854775808.0); say int(1.8446744073709552e19);` | `100000000000000000`, `9300000000000000000`, `-9.22337203685478e+18`, `1.84467440737096e+19`: an integer when the cut fits one (an unsigned one from 2^63), and perl's test below zero is `> IV_MIN - 0.5`, which is -2^63 again | 22 | D201: the Int between -2^63 and 2^63, both left out; a fault from 2^63 to 2^64; the Num otherwise |
| T471 | `say abs(-1e15); say abs(-2**60); say abs(-9223372036854775807-1);` | `1000000000000000`, `1.15292150460685e+18`, `9223372036854775808`: an integer for a whole Num below 2^53 only, and an unsigned one for -2^63 | 22 | D201: the Int for an integral Num; a fault for -2^63 |
| T472 | `my $a = -745.2; my $x = exp($a); die "x\n";` | exits 34: `exp` set ERANGE. A folded `exp(-745.2)` exits 255, and so does an `atan2` whose answer is subnormal | 22 | D202, D151: every underflow is noted, and an uncaught `die` after one faults |
| T473 | `say hex("_ff"), hex(""), oct("755 "), oct("7z"), oct("-10");` and `hex(" ff")`, `hex("ff_")`, `oct("789")` | `255`, `0`, `493`, `7`, `0` in silence; the last three warn `Illegal ... digit` and give `0`, `255`, `7` | 22 | D203: what perl takes in silence and whole; its silent stops and its warnings faults |
| T474 | `say ~5; say -1 & 255; say -1 >> 1; say 1 << 63;` | `18446744073709551610`, `255`, `9223372036854775807`, `9223372036854775808`: perl's unsigned 64 bits | 22 | D204: the answer below 2^63, a fault from there |
| T475 | `my $s = "0.99999999999999995"; say $s \| 0;` and the same after `$s + 0.5` | `0`, then `1`; but `int` and `abs` of the string are 1 whatever came before | 22 | D204: `substr`'s rule for operands, T103's fault |
| T476 | `say 1 << 64; say 1 << -1; say 8 >> -1;` | `0`, `0`, `16`, in silence | 22 | D204: agree, by hand (C leaves both undefined) |
| T477 | `my $x; $x \|= 5;` and `$x ^= 3`; `$x &= 5`, `$x <<= 1` | silent for the first two; `Use of uninitialized value` for the rest | 22 | D204: undef is 0 on the left of `\|=` and `^=`, D48's fault elsewhere |
| T478 | `say $x ~5;`, `say $x ~ 5;`, `say $x <<1;`, `say $x <<(1);` | each takes `$x` for a file handle, and dies or does not compile; `say $x &3` and `say $x << 1` are the operators | 22 | D207: T111's guess takes `~`, and `<<` hard against anything but a blank or `=` |
| T479 | `say srand(-1), srand(1.9), srand(" 42 "), srand("+5"), srand(true), srand(0), srand(4294967296);` and `srand(1e-5)` | `1`, `1`, `42`, `5`, `1`, `0 but true`, `4294967296`, and `Integer overflow in srand` for `1e-5`: perl reads the argument as a string; the seed is 32 bits | 22 | D205: an Int of 0 or more, a whole Num below 10^15, digits alone; the rest faults |
| T480 | `srand(42); say rand(); say rand(10); srand(3); say join " ", map { int rand 6 } 1 .. 10;` | `0.744525000061007`, `3.42701478718908`, `4 5 1 1 3 2 1 1 3 3`: perl's drand48, the same on every machine | 22 | D205: ported |
| T481 | `say sqrt(-1);`, `say log(0);`, `say log(-$z)` with `$z` = 0.0 | `Can't take sqrt of -1`, `Can't take log of 0`, `Can't take log of -0`: dies, not warnings | 22 | D202: faults |
| T482 | `if ($x = int(3.5))`, `if ($x = 1 \| 2)`, `if ($x = hex("ff"))`; and `rand(1)`, `time`, `srand(5)` there | `Found = in conditional` for the first three, which perl folds; silence for the rest | 22 | D207: D53 for the first, not for the second |
| T483 | `time;`, `int(3);`; `rand(10); srand(4); rand; srand;` | `Useless use` for the first two, silence for the rest | 22 | D207 |
| T484 | `say atan2(0, "-0");` and the same after `$s + 0`; `say atan2(0, -$x)` with `$x` = 0.0, and after `$x + 1` | `3.14159265358979`, then `0`; the same for the Num (T79) | 22 | D202: a fault, for a negative zero to `atan2` and a minus-zero string to any of the six |
| T485 | `say abs - 5;`, `rand + 1`; `rand * 2` | `Use of "abs" without parentheses is ambiguous`; `rand * 2` is `rand(*2)`, a glob | 22 | D207: refused |
| T486 | `say 6 & 3 == 3; say 6 \| 3 < 3;` | `0`, `6`, in silence: `&` and `\|` bind looser than the comparisons, and perl folds the comparison away before it would warn (T489) | 22 | D208: refused, as T489 is |
| T487 | `say abs("-1000000000000000.0"); say abs("-1e15");` | `1e+15`, then `1000000000000000`: a string with a point and no exponent is a float to `abs`, whatever was done with it before, and one with an exponent an integer | 22 | D201: such a string's `abs` is the Num, and printing it is D36's fault |
| T489 | `my $y = 3; say 6 & $y == 3; say $y == 3 & 6;` | `0`, `0`, and `Possible precedence problem on bitwise & operator` for each; not for `eq` and its kin, nor for `&=` (the review's finding 1) | 22 | D208: a numeric comparison without brackets as an operand of `&`, `\|` or `^` refused, constants too |
| T488 | `my $x = rand == 2;` and `!=`, `>`, `>=`, `\|`, `^`, `>>`, `&&`, `\|\|`, `? :`; and `rand < 1`, `rand << 1`, `rand & 1` | the first are operators, in silence; then `Unterminated <> operator`, `Use of bare <<`, and a call of `&1` | 22 | D207: `rand` and `srand` bare before the first list, refused before any other |

## Found proposing step 21

Each a row of `briefs/claims21.py`, which may give perl its stdin,
arguments and environment. D210 to D221 answer them.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T500 | `printf STDERR "%d-%s\n", 5, "a";` | `5-a` on stderr; the compiler took it since the merge of 15b and 16b and wrote `%d-%s` and the values after it: a WRONG | 21a | `printf` to a handle formats (D218); 4713 |
| T501 | `while (my $l = <STDIN>)`, `while ($l = <STDIN>)`, with brackets or `+`, an element on the left, `for (;$l = <STDIN>;)`, `... while $l = <STDIN>`, a last line `0` | `[0]` read: perl tests these with `defined`; not `until ($l = <STDIN>)`, `if (my $l = <STDIN>)`, `$go && ($l = <STDIN>)` | 21a | `defined` in the block `while`, the other loop shapes refused (D212); 4700, 4716, 4800 to 4808 |
| T502 | A line `\xC3\xA9` without `use open`; with it `\xE9`, a surrogate, past U+10FFFF, an overlong form, U+FFFF, U+FDD0; `\xC3` at the end of the input | `2` and `195`; with `use open` a warning for each; the cut character dropped in silence (`a\xC3` reads `a`, `\xC3` alone undef) | 21a | Bytes as characters; under `use open` every one a fault (D211); 4707, 4708, 4740 to 4749 |
| T503 | `@ARGV` and `%ENV` holding `é` | `2`: bytes, `use open` or not | 21a | Bytes as characters (D215, D216) |
| T504 | `$ENV{Z} = [1]; say ref $ENV{Z};` | the empty string: a store to `%ENV` is made a string | 21a | `%ENV` read-only (D216); 4750 to 4755, 4762 |
| T505 | `my @ARGV = (5);`, `my %ENV;` | taken in silence, the arguments and the environment hidden | 21a | Refused (D215, D216); 4838 to 4840 |
| T506 | `exit 256`, `exit -1`, `exit 2**40 + 5`, `exit 1.9`, `exit 1 + 1`, `exit 2 < 3`, `exit 0 \|\| 3` | `0`, `255`, `5`, `1`, `2`; `2` and `0` with a warning: exit is a named unary operator | 21a | The low eight bits; an operator after the argument refused (D217); 4720 to 4733, 4831 to 4834 |
| T507 | `try { exit 4 } catch ($e) { say "caught" }`; `exit` in a sub in a `map` | exits 4, nothing caught; exits | 21a | No `try` sees it (D217); 4727, 4728, 4733 |
| T508 | `f(<STDIN>)`, `my ($p, $q) = <STDIN>`, `(<STDIN>) x 2`, `map { <STDIN> } ...`, and **`$h{<STDIN>} = <STDIN>`** | every line that is left where a list is; and the key read first, where `$h{k()} = v()` calls `v` first (D80): perl reads the line into the element it has worked out | 21a | A readline is a list where an array is one (D211); the element refused when working it out reads or calls (D213); 4701 to 4706, 4809 to 4813 |
| T509 | `eof()`, `eof` | `eof()` is the files of `@ARGV`, or stdin; `eof` the handle read last | 21a | `eof(STDIN)` only (D214); 4709, 4826 to 4830 |
| T510 | `say $0;` | the path perl was given, which is not the compiled program's | 21a | Refused (D211); 4841 |
| T511 | `while (<STDIN>) { print "[$_]" }` | stores each line in perl's global `$_` | 21a | Refused (D212); 4800, 4801, 4806 |
| T512 | `chomp(my $l = <STDIN>);` | the line less its newline; at the end of the input `Use of uninitialized value $l in chomp` | 21a | In (D219); 4714, 4760 |
| T513 | `readline(STDIN)`, `<*.x>`, `<>`, `<FH>` | a line; a glob; the files of `@ARGV` or stdin; refused under `use v5.42` | 21a | Refused but `<STDIN>` (D211); 4814 to 4820 |
| T514 | `say exists $ENV{PERL_HASH_SEED} ? 1 : 0;` under the oracle | `1`: the oracle's perl has its seed in `%ENV` | 21a | One environment for both, the seed aside (D220) |
| T515 | `use open`, `while (my $l = <STDIN>) { print length($l), $l }`, `é` and `☺` | each line's characters | 21a | 4708 |

## Found by the review of step 21

The builder's own pass (no second agent could be started in the session
that built 21a): `briefs/step21-review/contexts.py`, 74 places a
readline stands, with and without `use open`, each under seven inputs,
held to perl. Its first run, `first-run.txt`: 860 the same, 90 faults,
70 refusals, and one WRONG under both `use open`s.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T516 | `my $l = <STDIN>; try { die $l } catch ($e) { print "caught $e" }` with stdin `0` | `caught 0 at FILE line 2, <STDIN> line 1.`: once a line has been read, a message of `die` or `warn` names the handle and how many lines it has given (not after `eof` alone, nor a read that found nothing) | 21a | Agree: the runtime counts the lines read and the message says so (D211); 4717, 4718 |

And then by a reader who did not write it (2026-11-28;
`briefs/step21-review/README.md`, with its programs): 3,829 runs of
about 2,400 programs beside perl, each given the same stdin, arguments and
environment, stdout, stderr and the exit status compared apart. Six ways
to be WRONG, T517 to T522; D222 and D223 are the reviewer's defaults on
them.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T517 | `exit - 1;`, `exit-1;`, `exit + 1;` | exits 255, 255, 1, and warns `Use of "exit" without parentheses is ambiguous` (`exit -1;` and `exit +1;` are silent): T94 again, `exit`'s argument being a named unary operator's. The compiler said nothing | 21a | Refused, by T94's rule (D217); 4851 to 4853 |
| T518 | `if (my $l = <STDIN>) { ... }` with no `else`; `unless ($l = <STDIN>) { ... }`; `... if $l = <STDIN>;`; `($l = <STDIN>) && 1`, `\|\| "f"`, in a `while`'s test and a `sort`'s block too | runs, and warns `Value of <HANDLE> construct can be "0"; test with defined()`: a line assigned as the left operand of `&&` or `\|\|`, which an `if` or `unless` with nothing after its block is. Silent for an `if` with an `else` or an `elsif`, in an `elsif`'s own test, as the test of `? :`, under `!`, on the right of `&&`, and before `//`. The compiler said nothing | 21a | Refused where perl warns, and before `//` (D222); 4854 to 4864; where perl is silent, 4892 |
| T519 | `my %h; $h{<STDIN>} = 1 ? <STDIN> : 2;` with stdin `a`, `b` | the key `a` and the value `b`: perl folds the constant test away as it compiles, and what is left is T508-order's assignment, the element first. `1 && <STDIN>`, `0 \|\| <STDIN>`, `2 > 1 ? ...`, `length("a") ? ...` the same. The compiler read the value first: key `b`, value `a` | 21a | A line read beside a constant test is refused (D222); 4865 to 4867, 4872 |
| T520 | `my $l; while (1 && ($l = <STDIN>)) { print "[$l]" }` with stdin `a`, `0`; `while (1 ? <STDIN> : 0)`; the same in `for (;;)` and under the `while` modifier | `[a\n][0]`: the constant folded away, the test is T501's and is tested with `defined`, so the last line `0` is read (and a bare `<STDIN>` left is stored in `$_`). The compiler tested for truth and stopped before the `0` | 21a | Refused, T519's rule (D222); 4868 to 4871 |
| T521 | `sub f() { return <STDIN> } f(); print <STDIN>;` with three lines | the last two: a call for nothing hands "nothing wanted" on to the `return`, and a readline there reads one line. Through a last statement, `(<STDIN>, 1)` (one), `(<STDIN>, <STDIN>)` (two), `(<STDIN>) x 2` (one), `? :`, `\|\|`, and a call handed on; `(<STDIN>)[0]`, `sort <STDIN>` and `[<STDIN>]` read all. The compiler read every line | 21a | Agree: an item of a given list reads one line when the sub was called for nothing, and a call among them is called for nothing (D211); 4890 |
| T522 | `sub f() { chomp(my $x = <STDIN>) } say f();`; `map { chomp(my $x = $_) } LIST` | `1`, what `chomp` took. The compiler gave the line: D219's assignment was the statement, and so the sub's value | 21a | No value, as `chomp($x);` is none (D130, D219): a fault when it is used, and refused as the value of a block; 4873, 4874, 4880, 4881, 4891 |

## Found proposing step 21b

Files and handles. Each is a row or several of `briefs/claims21.py`
(`STEP21B`); D270 to D283 are what was done.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T680 | `open(my $fh, "<", "in.txt"); die "x\n";`; `open(my $fh, "<", "nope.txt") or die "cannot: $!";` | exits 25: an `open` that works leaves errno at ENOTTY (perl asks whether the file is a terminal), and an uncaught `die` exits with errno. The second exits 2, with `cannot: No such file or directory at ...` | 21b | The language keeps perl's errno (D272); the model's `dies` through each |
| T681 | `my $l = <$fh>;` at the end of the file, then `die "x\n";`; `eof($fh)` there instead | exits 255: a readline that meets the end of its input sets errno to 0, for one value and for a list, stdin's too; `eof()` does not, and after either the end is not looked for again | 21b | Kept so (D272) |
| T682 | `my $l = <$fh>; warn "w";`, then `close($fh); warn "w";`, and `{ open(my $in, ...); my $l = <$in>; } warn "w";` | `w at FILE line 2, <$fh> line 1.`; after the `close`, and after the block that held the handle, no handle is named. `eof($fh)` makes `$fh` the handle read last; a read of stdin that finds nothing names none | 21b | A fault while a file's handle that has given a line is open; exact for stdin and for a closed handle (D279) |
| T683 | `print $fh f();` where `f` stores another handle in `$fh`; `print { print "block "; $a } g();` | to the first handle; `block` before `g` runs: the handle is worked out before the list | 21b | The handle first, copied (D278) |
| T684 | `print $o (1+2)*3;`, `print $o ("a") x 2;`, `print $o -1;`, `print $o !1;`; `print $x - 1;`, `print $x if $y;`, `print $x x 2;`; `print $o, "a";`; `print $o"a";`, `print $o \@a;` | `9`, `aa`, `-1` and nothing, to the file: after a handle the brackets are no argument list. The second three print `$x`. The comma prints `GLOB(0x...)a`. The last two warn `... found where operator expected` | 21b | perl's guess, narrowed: `(` and `\` after a handle refused, T111's refusals kept (D278) |
| T685 | `open(my $fh, "<", "in.txt"); my $g = $fh; my $l = <$fh>; open($fh, "<", "n.txt"); print scalar(<$g>); warn "w";` | the first line of `n.txt`, and `w at FILE line 2, <$fh> line 2.`: `open` of a variable that holds a handle opens that handle again, a copy sees it, and the count of lines goes on. Of a variable holding `5`, or `[1]`, it dies | 21b | Opened again in place; anything else a fault (D271) |
| T686 | `my $r = open(my $fh, "<", "nope"); say defined $fh ? "def" : "undef", " ", ref($fh);` | `def GLOB`: a failed `open` leaves a handle | 21b | So here (D271) |
| T687 | `close($fh); close($fh);`, `eof($fh)` of a closed handle; `<$fh>` and `print $fh` of one; `print` to a handle opened with `<`, `<$o>` of one opened with `>` | `1`, then the empty string and errno 9, in silence; `eof` true in silence; `readline() on closed filehandle $fh`, `print() on closed filehandle $fh`, `Filehandle $fh opened only for input`, `... only for output` | 21b | Each a fault (D277) |
| T688 | `open(my $fh, "<", undef)`; `open(my $f, "<", "in.txt\0x")`; `open(my $d, "<", ".")` and `<$d>` | `1`: a file with no name; a warning, `Invalid \0 character in pathname`, and false; `1`, and the read gives undef with `$!` `Is a directory` | 21b | Faults: D48's, a NUL in a name, what is not a plain file (D275) |
| T689 | `"e2: $!.\n"`, `"$!::x"`, `"$!->"`; `"$!{ENOENT}"`, `"$![0]"`, `"$!->[0]"`; `say "[$!]"` before any `open` and after one that worked | the words, then the text after them; an element of `%!`, of `@!` (a warning), a death; `[]` and `[Inappropriate ioctl for device]` | 21b | A string while the last `open` failed, else a fault; a subscript after it in a string refused (D273) |
| T690 | `open(my $a, "in.txt")`, `"<in.txt"`, `"<:raw"`, `"+<"`, `"< "`, a mode in a variable, `open my $g, "<", "in.txt" or die;` | each opens the file, in silence; a bareword handle does not compile under `use v5.42` | 21b | Three literals for the mode, three arguments, brackets (D270) |
| T691 | A file `caf\xC3\xA9`; `print $o chr(233);`; `print $o chr(9786);`; with `use open`, the same, and `x\xE9y`, `a\xC3` | 6 characters and one byte written, then `Wide character in print`; with `use open` 5 characters, UTF-8 written, `does not map to Unicode`, and the cut character dropped in silence | 21b | As stdin and stdout (D280) |
| T692 | `print $o "abc\n"; open(my $in, "<", "o.txt"); my $l = <$in>;`; `print $p "x" x 8191; say -s "p.txt"; print $p "y"; say -s "p.txt";`; a sub that opens, prints and returns, and the file read after it | undef: not in the file yet; `0` and `8192`; the dropped handle's text is there, perl having closed it as the sub returned | 21b | No file open twice when one writes (D276) |
| T693 | `while (my $l = <$fh>)` with a last line `0`; `if (my $l = <$fh>) { }`; `<$h{fh}>` | `[0]` read; `Value of <HANDLE> construct can be "0"`; a glob, of the handle's address | 21b | `<STDIN>`'s rules (D281) |

## Found by the review of step 21b

The builder's own pass, after the build (no second agent could be
started in the session): `briefs/step21b-review/hunt.py`, programs by
rule and by chance, each run by perl and by the compiler in a directory
of its own, stdout, stderr and the exit status compared; and two found
by reading perl's own account of `open` and of `$!` against the build,
and one, in steps before this one, by reading perl's own lexer for what
it takes for a handle. D284 to D286 are what was done.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T694 | `my @n = ("in.txt"); open(my $fh, "<", @n);`; `open(my $fh, "<", <STDIN>)`; with two names in `@n` | opens `in.txt`: what follows `open`'s mode is a list, to perl, an array there its elements and a line read every line; of two names it dies, `More than one argument to open`. The compiler took the array for its count, and tried to open a file called `1`: a WRONG | 21b | A name that is a list by how it is written is refused (D285); 6592 to 6596 |
| T696 | `warn $x -1;`, `die $x -1;`, `join $x -1, "a", "b"`, `reverse($x -1, 2)`, `sprintf($x -1)` | none compiles: `Missing comma after first argument to warn function`. perl's guess that a variable first after a list operator is a file handle (T111, T125) is made after every list operator. The compiler took each, since steps 10a and 15, and warned `4`, joined with `4`: programs that are no Perl | 21b (10a, 15, 16b) | Refused, by T111's rule (D286); 6605 to 6608 |
| T697 | `sub drop { $w = undef; return "s" } print $w drop(), "t";`, where `$w` holds the handle's one reference; `say { $h{fh} } forget(), "t";` where `forget` deletes the key; `printf $w "%s%s", $f->(), "t";` where the closure assigns `$w` | nothing is written, and stderr has `print() on unopened filehandle at FILE line N.` (`say()`, `printf()`): perl has the handle in its hand before the list is worked out (T683) and counts no reference for it, so a list that drops the last one frees the handle, and the file with it. With a copy of the handle elsewhere perl writes `st`. The compiler kept the handle and wrote `st` to the file: a WRONG (the file, and stderr) | 21b | Refused: no item of the list may change what gives the handle, a variable, an element's container or what references reach, itself or through a sub it calls (D287); 6609 to 6614, and 6632 for what stays in |
| T698 | `my $fh; sub pick { $fh = $o; return "nonl.txt" } open($fh, "<", pick()); print scalar(<$fh>);`; `open(my $fh, "<", name())` where `name`, written below, assigns `$fh`; `open($fh, "<", ($fh = undef) // "in.txt")` | perl dies as the `open` runs, `Can't use an undefined value as filehandle reference`, or (when the name left `$fh` undef and another copy lives) opens the copy's handle and leaves `$fh` undef: it makes the handle, or takes the one the variable holds, before the name is worked out, and then opens what it took. The compiler worked the name out first and opened what the variable held after it: it read `x` from `nonl.txt` through `$o`'s handle, where perl died: a WRONG | 21b | The handle first, as perl has it; and a name that can change the variable, itself or through a sub or a reference, is refused, for a `my` too (D287); 6615 to 6618 |
| T699 | `my $fh; sub pick { return defined($fh) ? "in.txt" : "nonl.txt" } open($fh, "<", pick());`; `open($g, "<", $g ? "in.txt" : "nonl.txt")`; `open(my $late, "<", below())` with `below` reading `$late`; `my $fh = 5; open($fh, "<", name());` where `name` prints | `in.txt` is opened each time: the variable holds its handle by the time the name is worked out, defined, true, `ref` `GLOB`. And a variable that holds a number stops perl, `Can't use string ("5") as a symbol ref`, before `name` is called. The compiler worked the name out first: it opened `nonl.txt`, a WRONG, and printed what `name` prints before its fault | 21b | The handle is made, or the variable looked at, before the name is worked out (D287); 6630 (`same`), 6631 (the fault before the name) |
| T695 | `say $!, g();`, `$! . g()`, `my @l = ($!, g());`, `$h{g()} = $!;`, where `g` opens something that fails another way; `say $!, $s + 0;` where the sum underflows | what `g` left in `$!`, `Is a directory`, and `Numerical result out of range`: `$!` is a variable of perl's own, read when the operator it is an operand of runs (D14). In a string it is made where it stands, and `my $e = $!;` reads it there. The compiler made the string where `$!` stood: a WRONG | 21b | `$!` stands in a string, or alone on the right of `=` to a scalar variable, and nowhere else (D284); 6597 to 6603 |
| T700 | `for my $i (1 .. 3) { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "$i\n"; }`; the same with `>`, a handle opened in a bare block, an `if` or a `try` and then the file opened again, a handle passed to a sub that prints, held by a closure that is dropped, in an array emptied, a hash's key deleted, a `foreach`'s or a `map`'s list | runs: perl closes the handle as its block ends, and `log.txt` holds `1`, `2`, `3`. The compiler faulted at the second `open` (D276): the `print` left the handle in a temporary slot, and a block's `my` in its slot, which no later statement wrote, so the collection D276 runs first still reached it. Loud, not WRONG | 21b | A frame in a call or an `open` says which slots it uses, and a collection empties the others (the variables past those in scope, the temporaries past those made); a `map`'s, a `grep`'s or a `sort`'s list and variable are let go as it ends; 6633 to 6645 (`same`), 6646 to 6650 (the faults that stay: a handle still held, by a variable, an array, a return, a caller, an argument) |

## Found merging step 21 into main

Found by the golden suite on the merged tree (2026-11-28); perl's
output is in `t/6904-merge21-void-call-gives-a-line.expected`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T720 | `sub plain() { return <STDIN> } plain(); my $l = <STDIN>; print $l;`, and `return (@a, <STDIN>)`, a branch of `? :`, the right of `\|\|` or `//` given back to a call for nothing | `2`: a call for nothing hands "nothing wanted" on to the readline, which reads one line (T521). Step 21a built that (`given`); main's D245 had since given a call for nothing code of its own (`genVoid`), which built what is given back as a list, and on the merged tree the call read every line left: a WRONG of the merge alone, in neither branch | 21, D245 | `genVoid` builds what it reaches as an item given back (`given`), as `return` does; a sort's list stays a list, as perl works it out whole (6904; 4890) |

## Found proposing step 19

Run 2026-11-27 under perl 5.42.0; each row is in `briefs/claims19.py`.
Numbered from T540.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T540 | `"ab" =~ /(?:(a)\|b)*/` in a list; `"aba" =~ /^(?:(a)\|(b))+$/` | `(undef)`; `("a", "b")`: perl forgets a group's value when a later time round takes another branch, and keeps it otherwise | 19 | Refuse a capturing group inside a repeated group (D231) |
| T541 | `"ab" =~ m\|a\\\|b\|` | `1`: an escaped delimiter that is a metacharacter is the metacharacter | 19 | Only `/` and the brackets (D227) |
| T542 | `"aa" =~ /a{ 2 }/`, `"aaa" =~ /^a{,3}$/`, `/a{/` | `1`, `1`, and a warning: blanks in braces, `{,n}`, a brace passed through | 19 | Refuse (D236) |
| T543 | `my $s = "aXbX"; my $t = $s =~ /X/g; $t = $s =~ /X/g; my @l = ($s =~ /X/g);` | `@l` empty: a list `/g` starts at `pos` | 19 | Refuse `/g` where one value is wanted (D233) |
| T544 | `"aab" =~ /a*/g`; `"ab" =~ /x*\|a/g` | `("aa", "", "")`; `("", "a", "", "")`: after a match of no length the next may not be of no length where it ended | 19 | Agree |
| T545 | `"\xe9" =~ /\w/`; `"\xa0"`, `"\x0b"`, `"\x85"`, `"\x{2028}"` `=~ /\s/`; `"\x{200b}" =~ /\s/` | all match but the last | 19 | Agree, with perl's own tables |
| T546 | `"\x{212A}" =~ /k/i`, `"\x{17F}" =~ /s/i`, `"\xdf" =~ /ss/i`, `"\x{FB01}" =~ /fi/i` | all match | 19 | Fault: `/i` on a string past ASCII (D230) |
| T547 | `!$x =~ /a/`; `@a =~ /1/` | warnings: a precedence problem; the match acts on `scalar(@a)` | 19 | Refuse (D234) |
| T548 | `("a" =~ /b/)`, `("a" !~ /a/)`, `("ab" =~ /(a)(x)?/)` in a list | `()`, `("")`, `("a", undef)` | 19 | Agree (D235) |
| T549 | `"a\n" =~ /\n^/m`; `"a\n\n" =~ /a$/`; `"a\n" =~ /$/g` | no; no; two matches | 19 | Agree |
| T550 | `"a" =~ /a$\|b/`; `my $n = 5; "5" =~ /^$n$/` | `1`; `1`: `$` before `\|` or `)` is an anchor, before a name a variable | 19 | Refuse a `$` anywhere else (D229) |
| T551 | `/(a)\2/`; `"b" =~ /(a)?\1b/` | dies as it compiles; no match | 19 | Refuse the first; agree |
| T552 | `"" =~ /(?:\b)*/` | `1`, and a warning: matches null string many times | 19 | Refuse a quantifier on what can be empty (D231) |
| T553 | `"b" =~ /(a*)?b/` in a list | `("")` | 19 | Refuse (D231): `a*` can be empty |
| T554 | `if ("a" =~ /(a)/) { } "b" =~ /(x)/; say $1;` | `a`: `$1` outlives its block and a failed match | 19 | `$1` is not in (D228) |
| T555 | `("a" x 60) . "b" =~ /^(?:a\|aa)*$/` | `0`, at once | 19 | Fault past the step limit (D232) |

## Found by the review of step 19

The builder's own pass, a generator of random patterns held to perl
(`briefs/step19-review/patterns.py`; no fresh agent could be spawned
for this step), and the build. Each row is in `briefs/claims19.py`. T560 to
T568 are the independent review's, a reader who did not write the step
(2026-11-28; `briefs/step19-review/README.md`, `differential.py`).

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T556 | `"aa" =~ /a{2}?/` | `1`, and a warning: a useless greediness modifier | 19 | Refuse `{n}?` (D238) |
| T557 | `"-" =~ /^[--0]$/`; `/[--\n]/` | `1`: `--` first in a class is a range from `-`; the second dies, a range backwards | 19 | Refuse `--` first in a class (D238) |
| T558 | `"a" =~ /a$ x?/x`, `"a" =~ /a$ #c\n/x` | `1`, `1`: under `/x` a `$` before a blank or a comment is an anchor | 19 | Agree (D238) |
| T559 | `"a)" =~ m(a\))`, `"aa" =~ m{a\{2\}}` | `1`, `0`: a backslash before a bracket of the delimiter's kind is kept, the character itself | 19 | Agree (D238); the proposal had refused it |
| T560 | `$s !~ /a/ =~ /1/` | an empty line, and a warning: Possible precedence problem between ! and pattern match; `!~` is `!` of a match, so it is T547 again | 19 | Refuse a `!~` match unbracketed on the left of `=~` or `!~` (D239) |
| T561 | `for ("a") { say "1" =~ /a/ ** 2; }` | `1`, in silence: `**` binds tighter than `=~`, so the right side is `/a/ ** 2`, `$_` matched and raised, and that number is the pattern. **The compiler printed `0`.** | 19 | Refuse `**` after the pattern of `=~` or `!~` (D239) |
| T562 | `"\x04-" =~ /\x4-/`, `/[\x4]/` | `1`, and a warning: Non-hex character '-' terminates \x early, for anything after one hex digit but the pattern's end | 19 | Refuse `\x` and one hex digit (D239); the build had refused it before a letter or a digit only |
| T563 | `"ab" =~ /b$#c` and a newline, `/x` | dies: `$#c` is the last index of an array `@c`; with nothing after the `#`, `$# is no longer supported as of Perl 5.30`. T558 had `$` before a comment for an anchor: it is one before a blank, and before `#` it is `$#` | 19 | Refuse `$#` under `/x` (D239) |
| T564 | `"aa" =~ /a{02}/`, `/a{1,03}/` | dies: Invalid quantifier in {,} | 19 | Refuse a count with a leading zero (D239) |
| T565 | `/[:alpha:]/`, `/[.a.]/`, `/[=a=]/`, `/[:word]/`, `/[.,ord]/` | each matches as the class of those characters, and warns: POSIX syntax [: :] belongs inside character classes; perl guesses at near misses too (`[:alph:]`, `[xdigit:]`, a stray character before the name), and `[:a:]`, `[http:]` and `[\:alpha\:]` are silent | 19 | Refuse a class with `:`, `=` or `.` twice, or one of them and three letters in a row, unescaped: wider than every shape perl was seen to warn of: 2,361 of 344,164 classes, none missed (`briefs/step19-review/posix-classes.pl`; D239) |
| T566 | `/[^\d\D]*/`, `/[^\S\D]{2}/`, `/[^ \x{0}-\x{10FFFF}\S]{0,0}/` | warns: matches null string many times, or Quantifier unexpected on zero-length expression: a class of no character is of no length to perl | 19 | Refuse a negated class that leaves no character (D239) |
| T567 | `" " =~ /[\N{U+41} ]/x`; `/[\N{U+41}#]/x` | `0`: after `\N{U+...}` under `/x` perl skips blanks and a comment, in a class too, where it skips them nowhere else (`/[ \N{U+41}]/x` and `/[\x{41} ]/x` are `1`); the second dies, Unmatched [. **The compiler printed `1`.** | 19 | Refuse `\N{U+...}` before a blank or `#` in a class under `/x` (D239) |
| T568 | `("x" x 2260) =~ /x+y/`; `(" " x 5000) . "x" =~ /\s+$/`; `("a" x 28) =~ /(a+)+b/` | `0` at once, each: perl looks for the `y` first, or gives up early | 19 | The fault past the step limit (D232), where it was not expected: a failing match that begins with a repeat is quadratic here, and faults on a run of about 2,250 characters; and the limit is the same for every string, so it is a limit on a string's length too: `/needle/` faults on twelve million characters with no needle before the end, `/(\w+)/g` on 4.5 MB of words, `/^a*$/` on four million `a`. Not WRONG; for Stevan (D239's note). **Answered since** (D240 to D244): the matcher remembers where it has been, and each of these is perl's answer, in time that grows with the string |
| T569 | `my @l = "ab" =~ /x??\x{100}\|.+/g;` | `a b`: after a lazy quantifier before a character past U+00FF, which a string perl keeps as bytes cannot hold, perl 5.42 leaves its "lazy" mark set, and the next quantifier it runs is lazy too. For an equal string kept as UTF-8 (`utf8::upgrade`, or `substr` of a wider one) it prints `ab`: **two answers by the string's past. The compiler printed `ab`.** Also `\w+?[\x{100}]`, `x{2,3}?\x{212a}`, `(x)??`, `x??y\x{100}`; not `x?\x{100}`, `x??\x{ff}`, `(?:xy)??\x{100}` | 19 | Refuse a pattern with a lazy quantifier and a character past U+00FF written in it (D239); `briefs/step19-review/pasts.py` asks perl of every taken pattern, as bytes and upgraded |
| T570 | `"b&aaaa" =~ /b+&(?:a{2}){2}/`; `"bxaaaay" =~ /b+x(?:a{2}){2}y/`; `"bxaa" =~ /.+x{1}(?:a{1}){2}/` | `0`, each, **and each pattern matches its string: a bug of perl 5.42's.** Its optimiser works out a string every match must hold, and for a count of one string inside a group repeated at least twice it works it out wrongly (`use re "debug"`: `floating "b&aa" at 2..`, `floating "bxaay"`), when something of any length stands before. `(?:aa){2}`, `(?:a{2})+`, `(?:.{2}){2}` and `b&(?:a{2}){2}` are right. **The compiler printed `1`.** Found by the generator once in 700,000 matches; `briefs/step19-review/counts.py` then found 714 such patterns in 20,000 of the family | 19 | Refuse a count `{n}` of one string inside a group repeated at least twice (D239): every one of the 714 |

T571 to T574 came with the answer to T568 (2026-11-28; D240 to D244,
`docs/PLAN.md`, "The step limit, a proposal"): the first from the
review's notes, the rest what a matcher that remembers where it has
been must not get wrong, and what perl itself is slow at.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T571 | `"aaa" =~ /(a+ ?)/x`; `/(a{1,2} +)/x`; `/(a+ *)/x`; `"a" =~ m /a/` | `a`; `aa`; dies, Nested quantifiers; `1`. Under `/x` perl reads a `?` or a `+` past blanks into the quantifier before it, lazy and possessive; and it takes blanks, and the end of a line, between `m` and its delimiter | 19 | Refused as before, with messages that say so (they had said perl does not compile the first, and had taken the `m` for a string on the right) |
| T572 | `"abcab" =~ /^(a\|ab)(?:b\|x)?c\1$/`; `"abcab" =~ /^(a\|ab)b*c\1$/` | `1`, `1`: with the group `a` the `c` is come to at the third character and the match fails at the end; with `ab` it is come to there again, and matches. The same place of the pattern at the same place of the string, and two answers, by what a group holds | 19 | Nothing is remembered for a pattern with a backreference (D240) |
| T573 | `"baa" =~ /a*/g`; `"aab" =~ /a*/g` | `\|aa\|`, three matches, and `aa\|\|`: the match after one begins where it ended, and goes again through places of the pattern the last match went through there | 19 | What was tried at the byte a match ended at is forgotten before the next (D240) |
| T574 | `(("hay " x 700000) . "needle" . (" hay" x 10)) =~ /((?: hay)+)$/`; `(("a" x 60) . "b") =~ /^(b?)(?:a\|aa)*\1$/` | **neither within a minute** (the first was stopped after 110 seconds): perl tries the group from each of 700,000 starts and each runs on to the needle; and with a backreference perl remembers nothing either. (The matcher answers the first in a tenth of a second, a capture of 40 characters, and faults at the second.) | 19 | No test asks perl for either (T131's kin): a test of a long match is one perl is quick at, by a string it looks for first or a failure at the first character |

## Found merging step 19 into main

Found by the interaction programs of the merge (2026-11-28,
`briefs/merge-19/`); perl's output is pasted from a run.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T721 | `my $s = 'aaa'; sub f() { return $s =~ /a/g } f(); my @l = $s =~ /a/g; say scalar(@l);`, and the match in a list given back, a branch of `? :`, a sub with no name, a method, a call for nothing inside another sub | `2`: a call for nothing hands no context on, and a match under `/g` there matches once, as for one value, and leaves `pos` where it ended, so the next match of the string starts there. Step 19 cut `pos` (D233) and refused a `/g` match where one value is wanted, but a sub's value given back to a call for nothing was built as a list by main's D245 code, which step 19 never met: the merged tree printed `3`, a WRONG | 19, D245 | D245's fault holds for a match under `/g` given back to a call for nothing, raised as the `return` begins (`voidGlobal`, shapes.ts; 6905) |

## Found by the review of 2026-11-29

Found by reading the checker's and the code generator's `listy` side by
side (`briefs/review-2026-11-29.md`, W1 to W3); each row is a program in
`briefs/claimsfuzz.py`, perl's output pasted from a run. D322 answers
them.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T782 | `sub f($p, $q, @r) { return "$p $q @r" } my $x = 1; say f($x, ($x = 5), "ab" =~ /(a)(b)/);`; the same with `g()` assigning `$x` for `($x = 5)`, through a method call, through a reference to a sub, and with `<STDIN>` for the match | `5 5 a b` (`7 0 a b`; `5 5 a` for the line `a`): a match or a readline among the arguments is a list, so the code generator built them all as one copied list, reading `$x` at its turn, after the change, as perl does; but the checker's own `listy` did not count a match or a readline, so D76's walk took the arguments as places and let the later change by. The language printed `1 5 a b` | 8, 19, 21a | Refused by D76's walk (D322: one `listy`, in `shapes.ts`; 8100 to 8104) |
| T783 | `my $v = (5,6,7)["2 0" =~ /(\d)/g]; say $v;` | `5`: the one index is a list, `(2, 0)`, so the slice is `(7, 5)` and gives its last element where one value is wanted. The language printed `7`: the checker's `listy` did not see the match, so the slice was not refused there | 9a, 19 | Refused, a slice where one value is wanted (D322; 8105) |
| T784 | `my $v = (5,6)[<STDIN>]; say "[$v]";` with the lines `1` and `0` | `[5]`: the readline is every line left, the same way. The language printed `[6]` | 9a, 21a | Refused, as T783 (D322; 8106) |

## Found by the review of D323

The adversarial review of D323, class methods, before they were built
(2026-11-29; the programs and perl's outputs are its, each run under
5.42). Each WRONG was a reading of D323 as first written; the decision
as amended, and the build, answer every one, and `t/8502` to `t/8509`
and the resolver's unit tests hold them.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T785 | `class A { sub B { return "Z" } method go { return B->name } } class B { sub name($c) { return "class B, given $c" } } class Z { sub name($c) { return "class Z, given $c" } } say A->new->go;`; and `class C { sub N { return "Z" } }` beside `class C::N`, `C::N->name` at the top level | `class Z, given Z` both times: perl calls the sub `B` (or `C::N`) and takes what it gives for the class. The language would have printed `class B, given B` | D323 | Refused: a class method named as a class is, or `N` of `C` beside `C::N`, as a method is (D178, T425) |
| T786 | `class T { sub DESTROY { print "gone\n" } } { my $o = T->new; } say "end";`; `sub isa { 1 }` with `$t isa U`; `sub END`; `sub new($c) { "custom" }` | `gone` then `end`; `isa` for an object of another class; `x` then `end`; `Subroutine new redefined` and an empty `ref`: each name is perl's own. The language would have printed `end`, `not`, `x`, `[T]` | D323 | Refused: a class method's name takes a method's checks, METHOD_RESERVED, `__`, `_` and `SIG` (D178, T409, T416, T423, T732) |
| T787 | `class T { sub length($c, $s) { return 99 } method go($s) { return length($s) } } say T->new->go("abc");` (and `ref`, `lc`, `join`, `sprintf`, `int`, `push` and others) | `Ambiguous call resolved as CORE::length(), qualify as such or use &` on stderr, then `3`: a sub of the class's package named for a builtin makes perl warn wherever the class uses the builtin; a method of the name does not | D323 | Refused: a class method takes a top-level sub's rule, no word of perl's (D21, T28) |
| T788 | `class T { my method of { return "lexical" } sub of($c) { return "class sub given $c" } method go { return $self->&of } } say T->of;` | `Method of redefined`, then dies `Can't locate object method "of" via package "T"`; the other order prints `class sub given T` and `lexical` | D323 | Refused in either order: a `my method`, a method and a class method of one name in a class are redefinitions (T409) |
| T789 | `my $x = "a"; class P { sub other($c) { $x = "b"; return "P" } } class T :isa(P) { sub of($c) { return $c->other } } class U :isa(T) { sub other($c) { return "U" } } say $x . "-" . T->of();`; the same through `__CLASS__->kind` | `b-P`: `$c->other` on `T` reaches the parent's, which changes `$x`, and perl reads `$x` late. Read as D323 first had it ("the class written in and the classes below it"), the walks would not see `P::other`, and the language would have printed `a-P` | D323, D69 | The calls reach, and the walks see, the class method each class at or below the one written in answers to, its own or a parent's: refused by D69 |
| T790 | `my $x = "a"; class T { sub make($c) { return $c->new } } class U :isa(T) { ADJUST { $x = "b" } } say $x . "-" . ref(U->make);`; and `my @l = ($x, U->make);` with `make` giving `ref($c->new)` | `b-U`, and `b U`: the subclass's `ADJUST` runs. A walk that saw only the class written in would have printed `a-U` and `a U` | D323, D69, D76 | `$c->new` is seen as `__CLASS__->new` is, every class below's defaults and `ADJUST`s: refused by D69 and D76 |

## Found by the benchmarks

Found by the first run of `make bench` (D325) and by the report on perl's
core it led to, and not WRONGs: the output is perl's, only too late.
Each row is a program in `briefs/claimsfuzz.py`, perl's output pasted
from a run. (Committed first as T785 and T786, and renumbered on merging
main, which has its own.)

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T791 | `my $s = ""; $s .= "x$_," for 1 .. 1_000_000; say length $s;` | `7888896`, in 0.06 seconds: perl grows the string where it is. The language copied the whole string at every `.=` (a string is immutable, D24) and collected about as often, so that 10,000 appends took 0.02 seconds, 20,000 took 0.08, 40,000 took 0.5 and 80,000 took 3.1, and a million would take hours. `bench/append.pl` stopped at its timeout | 3 | Agree in time: an append into room after the string, which no program can see (D326; 8301) |
| T792 | `my @q = (1 .. 1_000_000); my $s = 0; while (@q) { $s += shift @q } say $s;` | `500000500000`, in 0.05 seconds: perl moves where the array starts. The language moved every value behind the first at each `shift`, so that 100,000 took 1.65 seconds and a million minutes. Found by reading the runtime for the report of `briefs/perl-core/`, not by `make bench`, whose queue stayed short | 9 | Agree in time: the start moved, and the room it leaves used by `unshift` (D327; 8302, `bench/queue.pl`) |

## Found taking in D330

Where perl's reading of a dereference without braces, or of `$_` left
out, is not what it looks like (2026-11-30; each program run under
5.42, its output pasted). D330 refuses or faults each, and `t/8710` to `t/8720` hold them (T797
in the lexer's unit tests: `%$r` after a value is the modulus, which the
oracle's reading rule would take for a whole hash).

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T793 | `my $x = "x"; my $s = \$x; print $$s "a";`; and `my $x = 1; my $s = \$x; print $$s -1;` | The first takes `$$s` for a file handle, `String found where operator expected`, then dies `Can't use string ("x") as a symbol ref`; the second prints `0`, a subtraction, where `print $x -1` takes `$x` for the handle (T26) | D330 | `$$s` first after `say`, `print` or `printf`, a blank and a value after it: refused; before an operator it is the value |
| T794 | `my @l = map $_ => 1, "a", "b"; say "@l";` | `1 a b`: the fat comma ends the expression, and the list is `(1, "a", "b")` | D330 | Refused: `=>` after `map`'s or `grep`'s expression |
| T795 | `my $r = [1, 2]; say @$r [1];`, `say $$r [1];`; and `say "$$r [1]";` | `2` and `2`: perl reads on past the blank into a slice and an element; in a string the blank ends it, and `"$$r [1]"` dies `Not a SCALAR reference` | D330 | Refused in code: a blank before the subscript of a dereference without braces. In a string it is text, as perl has it, and `$$r` the scalar through `$r` (a fault, D107) |
| T796 | `for ("abcd") { say length / 2; }`; `for ("2.7") { say int + 1; }`; `for ("ab") { say length . "x"; }` | `Search pattern not terminated`; `Use of "int" without parentheses is ambiguous`, then `1`; `2x`: after a named unary operator perl reads a term where it can, and `/` begins a pattern, `+` a sign | D330 | `$_` is read only where the expression ends; before any operator the builtin with nothing after it is refused |
| T798 | `for ("ab") { say uc /a/ }`; `say lc /(A)/i`, `defined /x/ ? 1 : 0`; and `uc(/a/)`, `length m{a}` | `Warning: Use of "uc" without parentheses is ambiguous`, then `1`, and the same for `lc` and `defined`; the last two print `1` in silence. Found by the review of D330: the language printed `1` and no warning | D330 | Refused: a named unary operator with `/.../` hard after it; brackets or `m{...}` say it (8721) |
| T797 | `my $r = [1]; my $n = 5; say $n %$r ? "rest" : "none";` | `rest`: after a value `%$r` is the modulus by the reference's address | D330 | The modulus, as here: a fault, a reference where a number is wanted (D112) |

## Found proposing step 17b

Run 2026-12-01 under the roles perl (`tools/perl-roles/build.sh`, D181,
D186), each a row of `briefs/claims17.py`. D332 to D334 answer them.

| | Program | the roles perl prints | Step | Way out |
|---|---|---|---|---|
| T799 | `role Y`; `role X :does(Y)`; `role Z`; `role A :does(X, Z)`; `class C :does(A)`, each with a field's default and an `ADJUST` that log; with a parent `P :does(RP)` below `C :isa(P) :does(RC)` | `Y.f X.f Z.f A.f C A X Y Z`; `RP.f P.f RC.f C.f P.adj RP.adj C.adj RC.adj`: still perl's two passes (T400), every field first and then every `ADJUST`, each pass class by class from the root. In the first, a class's roles' fields come before its own, and a role's sub-roles' before the role's; in the second, a class's own `ADJUST`s come first, then its roles', a role's before its sub-roles'. Through the roles the two passes go in opposite orders | 17b | Agree (D332): the obvious build runs both in one order |
| T800 | `role B { field $x :param; ... } role L :does(B) { } role R :does(B) { } class C :does(L, R) { } C->new(x => 7)` | dies `Required parameter 'x' is missing for "B" constructor`: a `:param` field reached through a diamond, B being composed twice (T813). Without `:param` it is fine (`42`), and through one chain too (`20`). **Since D336's mending, `7`** | 17b | Agree, now that the branch composes B once (D336); D333's refusal of it is withdrawn |
| T801 | A role's `field $x :param` beside the class's `field $y :param(x)`, another role's, or a parent's, then `C->new(x => 5)` | dies `Required parameter 'x' is missing for "C" constructor` (or `"S"`, or `"R"`): the first takes the argument, and the second finds it gone. Two classes of one chain are a compile error (`17-param-collide`); a role is not checked | 17b | Refuse a parameter's name twice anywhere in what a class is made of (D333) |
| T802 | `role R` with a field whose default logs and an `ADJUST`; `class P :does(R)`; `class C :isa(P) :does(R)` | `f f a a`: two copies of R's fields in the instance, each default and `ADJUST` run twice; C's copy of R's methods hides P's | 17b | Refuse a class doing a role that a parent already does (D333) |
| T803 | `class C :does(R, R)`; `method m` twice in a role | the first accepted in silence; the second warns `Method m redefined` and the second runs | 17b | Refuse both (D333; T409 for a class) |
| T804 | A role's `method x` and the class's `field $x :reader`; a role's reader `x` and the class's `method x`; a conflict between two roles' `v` and the class's reader `v` | `Method 'x' conflicts between "R"` (one role named); `class`; `Method 'v' conflicts between "A" and "B"`: a reader does not resolve a conflict nor override a role's method, though a role's reader is overridden by a class's method | 17b | Refuse where perl refuses, agree where it runs (D333) |
| T805 | `"C" does R`, `"R" does R`, `42 does R`, `undef does R` | `1000`: a string is looked up as a class's name, where `"C" isa C` is false | 17b | A fault for what is neither an object nor undef; undef is false (D333) |
| T806 | `$o does $n` with `$n = "R"`; `$o->does("R")`; `method does` in a class; `sub does` in main | `1`, `1`; the class's method runs; `Ambiguous call resolved as CORE::does()` | 17b | Refuse: the right of `does` is a role's name; `does` is no method's name nor a sub's, and `->does` is refused as `->DOES` is (D333, T416) |
| T807 | `$c does P`, P a class; `$c isa R`, R a role; `$o does Nope` | `000`, in silence | 17b | Refuse each: false whatever the object, so a mistake (D333) |
| T808 | A role's `m` and the parent's `m`; two roles' `s` and the parent's `s`; a required `v` and a parent's reader `v`, another role's `name`, the class's reader `name` | `role`: a role's method beats one inherited; a conflict all the same; `4`, `hi n`, `r`: each satisfies the requirement | 17b | Agree (D332), and refuse the conflict |
| T809 | `method m($x);` in a role; `method m :lvalue;`; a required `m` and the class's `my method m`; a required `v` and a parent's class method `sub v` | a syntax error; accepted; `Method 'm' is required but not provided`; accepted in silence | 17b | A required method is `method NAME;` and nothing else; a `my method` does not satisfy it (agree); a name both a method and a class method is refused already (D323) |
| T810 | `say $o does R ? "y" : "n"`, `$o does R == 1`, `!$o does R`, `$o does R + 1` | `y`, `y`; `Possible precedence problem between ! and role composition test`, then `n`; `Bareword "R" not allowed`: `does` takes an expression on its right, as `isa` does | 17b | `isa`'s rule (D333): beside `==`, `&&`, `? :` and looser, bare; brackets otherwise |
| T811 | A role's `$x` and a parent's `$x`; a role's `@x` and the class's `$x`; two roles' `$x` | `12`; `1`; `Field '$x' conflicts`: a field conflicts with one of the same sigil and name in the class or its other roles, not with a parent's | 17b | Agree, the conflict a refusal (D332) |
| T812 | `:does(A,B)`, `:does( A, B )`, `:does(A ,B)`, a newline in it, `:does(A) :does(B)`, `:does(main::A)`, a role `r`; `:does(A B)`; `:does(A::)` | all taken alike; `Invalid version format`; `Can't locate A/.pm` | 17b | One spelling, `:does(A, B)`, once; a role's name obeys a class's (D178, D333) |

## Found by the review of step 17b

A reader who did not write the proposal, given it and the roles perl
(`briefs/step17b-review/FINDINGS.md`, whose number each row gives).
Every program is kept there and is a row of `briefs/claims17.py`
(`R17b-...`). D335 answers each but T813 and T814, which D336 answers.

| | Program | the roles perl prints | Step | Way out |
|---|---|---|---|---|
| T813 | `role B` with a field and an `ADJUST` that log; `role L :does(B)`, `role R :does(B)`; `class C :does(L, R)`; and `class C :does(L, B)` (1) | Before D336's mending, `B.f L.f B.f R.f C.f C.adj L.adj B.adj R.adj B.adj`: a role reached by two paths was composed once a path, its fields doubled and its code run twice; only a written `:does(B, B)` was collapsed. D332(a) said once, from a probe with methods alone. **Since the mending**, `B.f L.f R.f C.f C.adj L.adj B.adj R.adj`, and `B.f L.f C.f C.adj L.adj B.adj` for `:does(L, B)` | 17b | Agree with the mended perl (D336) |
| T814 | `role B { method m { "B" } } role L :does(B) { method m { "L" } } role R :does(B) { }`, `class C :does(L, R)` and `:does(R, L)` (2) | Before D336's mending, `L` and `B`: through a diamond, which method won moved with the order `:does` names the roles. **Since the mending**, `Method 'm' conflicts between "L" and "B"` either way | 17b | Agree with the mended perl: a conflict (D336) |
| T815 | `role R { method m { $nope } } say "hi";`; a field named above its declaration; two sub-roles with a field of one name, and no class doing the role (3) | `Global symbol "$nope" requires explicit package name`; dies; `Role composition errors in "L"`: a role is compiled where it stands, whatever does it | 17b | Read every role once where it stands, with the checks perl makes there (D335) |
| T816 | `role R { method m { $late } } my $late = 5; class C :does(R) { }` (4) | `Global symbol "$late" requires explicit package name`: a role's names are the role's place's, and its order its own | 17b | Resolve a role's names at the role, in its written order; the copies change only places (D335) |
| T817 | `sub R { "Q" }` and `$o does R`; `method R` in a class doing R; a role's method `R`; `method N` in `C` beside a role `C::N`; a class method `R` (5) | `0`: `does R` calls the sub; `Cannot invoke method "R" on a non-instance`; `Too few arguments for subroutine 'Q::R'` | 17b | No sub, method, reader, writer, `my method` or class method named as a role, nor `N` in `C` beside a role `C::N` (D335; T407, T425) |
| T818 | A class's `:writer` beside a role's `set_x`; a class's reader or writer beside a role's reader or writer; a role's writer beside the class's method (6) | `Method 'set_x' conflicts between "R"`, the same for the next two; `class` | 17b | Refuse a class's reader or writer beside a role's method, reader or writer of its name; a class's method over any of them (D335) |
| T819 | One role at two offsets: `C :isa(P) :does(R)` and `D :does(R) { field $d }` (7) | `cpod`: each class reads its own copy's place | 17b | Copies are deep, every node new; a `same` test (D335) |
| T820 | A role's method, or reader, over its sub-role's method or reader; a role's method resolving its sub-roles' conflict (8) | `L` in all four | 17b | Agree: a role is composed over its sub-roles, its own winning (D335) |
| T821 | The class's `$x` beside its role's sub-role's `$x`; a role's `$x` beside its own sub-role's (9) | `12` before D336's mending, which judges fields by the role each comes from and over every role a class is made of, and since it `Field '$x' conflicts between "C" and "B"`; `Field '$x' conflicts`, at the role, both before and since | 17b | Refuse both: a field's name once in a class and every role it is made of (D335, Stevan's simpler rule), which the mended perl now agrees with |
| T822 | A class's `my $x` beside a role's field `$x`; a role's `my $x` beside the class's field `$x` (10) | `6`; `5` | 17b | Agree: 17a's guard takes the fields of the code's own origin (D335) |
| T823 | A required `v` and a parent's class method `sub v`; a required `x` and the class's writer `x` (11) | `sub`; `1`: a class method and a writer each meet a requirement | 17b | Refuse a class method there (D323's rule over a required name); agree on a writer (D335) |
| T824 | `role B { field $b = 1; } role L :does(B) { method m { $b } }` (12) | an empty line, `Use of uninitialized value in say`: a sub-role's field read as undef, a bug of the branch's | 17b | Refuse: a role sees its own fields alone (D335) |
| T825 | `P :does(B)`, `C :isa(P) :does(L)`, `L :does(B)`; and `P :does(L)`, `C :isa(P) :does(B)` (14) | `B.f B.f B.a B.a` both ways | 17b | T802's refusal compares every role each side does, sub-roles too (D335) |
| T826 | `ref $o does R`, `defined $o does R`, `@a does R`; `method m;` beside `method m { ... }` in one role (15, 16) | `y`, `n`, `0`; `def` | 17b | Faults (D333: what `does` is handed is no object), each a test by hand; refuse the second, a method twice (D335) |

## Found by the review of step 17b's build

A reader who did not write the build, given it and the roles perl
(`briefs/step17b-build-review/FINDINGS.md`, whose number each row gives;
each program a row of `briefs/claims17.py`, `B17b-...`). D337 answers
both, and the four messages the review found untrue: `__CLASS__->m` of a
class method in a role (06), a class method beside a role's method (07),
a reader and a method of one name in a role (08), a `my` beside a role's
field (09).

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T827 | `role A { field $fa = "A's field"; } role B { field $fb = "B's field"; my method get { $fb } method via { $self->&get } } class C :does(A, B) { }`, `C->new->via`; the same below a parent with a field, and over a sub-role with one (1) | `A's field`: the roles perl compiles a role's `my method` with the field's place in the role and never moves it, so in a class it reads, or changes, another's (`changed / B's field / changed` below a parent). Its other subs are moved | 17b | Refuse a field named in a role's `my method`, or in a sub with no name in one (D337) |
| T828 | `my $x = "file"; class C { field $p1 = $x; field $x = "field"; field $q1 = $x; ... }`; the same in a role (2) | `file file field`, and plain 5.42 the same: once a default has named the file's `$x`, every default below it reads the file's, though the field is declared between; the methods read the field | 17a, 17b | Refuse a field named as a file variable that a default above it, of its origin, names (D337) |

## Found proposing step 17c

Run 2026-12-01 under perl 5.42.0, each a row of `briefs/claims17.py`
(T829 to T835, `17c-copy`, `17c-new-odd`): what a blessed reference does,
which the referee of representations translates a class into (D338), and
what perl's `class` refuses. D338 to D340 answer them.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T829 | `my $s = bless [1, 2], "Stack"; my $r = \@$s;`, `ref $r`, `$r == $s`; `ref \@c` of a copy `@c = @$s`; the same of a hash and a scalar | `Stack`, `same`, `ARRAY`, `R`, `E`: the class is the referent's, so a new reference to the instance's array is the instance | 17c | Agree (D339): the class goes on the block, not on a reference; a deref of an instance is still an array, a hash, a scalar |
| T830 | `my $f = sub { 42 }; my $s = bless $f, "Supplier"; ref $f`; then `bless $f, "Consumer"`, `ref $s`, `$s == $c` | `Supplier`, `Consumer`, `same`: `bless` changes the caller's code, and a second class takes the first object too | 17c | Wrap (D340): the instance is a new sub that calls the one given, so `ref $f` stays `CODE` (`T830-wrapped`) |
| T831 | `package C { sub keys { 1 } sub t { ... keys %h } }`; the same with `push`; `class C { method keys { 1 } method t { ... keys %h } }` | `Ambiguous call resolved as CORE::keys()` and `CORE::push()` on stderr, then the builtin's result; under `class`, no warning. Within the sub's own body, no warning either (`T831-own-body`) | 17c | The referee installs each method once the program is compiled (D338), so the translation warns where `class` does; the builtin is the builtin in both |
| T832 | `class X :repr(ARRAY) { }`, under perl 5.42 and the roles perl | `Unrecognized class attribute repr` | 17c | A referee of its own (D338) |
| T833 | `my %h = (a => 1, a => 2)`; `my %g = (1, 2, 3)` | `2`, and 1 key, in silence; `Odd number of elements in hash assignment`, a warning, and 2 keys | 17c | Both a fault in a `HASH` representation's `new` (D340), as a `:param` given twice is (D187) |
| T834 | `my $s = sub :isa(Supplier) () { 1 };` | `Invalid CODE attribute: isa(Supplier)`, at compile time (exit 2) | 17c | Cut (D340): `Supplier->new(sub ...)` |
| T835 | `reftype` of a `class` instance and of a blessed scalar; the scalar printed; a blessed scalar that holds a reference, then a number (`T835-ref`) | `OBJECT`, `SCALAR`, `E=SCALAR(0x...)`; `REF`, then `SCALAR` | 17c | `reftype` is perl's (D339): `SCALAR`, or `REF` while the scalar holds a reference, as of any scalar's reference (T242); printed, D112's fault, as any reference |

## Found by the review of step 17c's proposal

A reader who did not write the proposal or the referee, given them and
perl (`briefs/step17c-review/FINDINGS.md`, 11 findings, each program
beside it; each statement a row of `briefs/claims17.py`). D341 answers
them. Findings 4 to 9 were the referee's scanner and words, mended in
`tools/repr-referee/` and tested there.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T836 | `method hook () { }` (and an empty `my method`, a body of `;`), its list counted and its one value tested (1) | `0`, `undef`, by the blessed package and perl's `class` alike; **the referee printed `1`, `defined: 1`**: its check of the instance was the body's last statement | 17c | The referee's mistake, mended (D341): its check gives back nothing |
| T837 | `my $f; $f = sub { ref(__SUB__) . " " . (__SUB__ == $f ? "f" : "not f") }`, called itself, through a `CODE` instance, and through an instance of an instance (2) | `CODE f` three times: `goto &$f` leaves `$f` running, so `__SUB__` is the code given | 17c | Agree (D341): the instance holds the code given and a call through it calls that, with it as `self`; an instance of an instance holds the innermost code. A copy of the function and its captures would print `Supplier not f` |
| T838 | A blessed array `isa ARRAY`, an unblessed one; a blessed scalar holding a reference `isa REF` and `isa SCALAR`; a blessed sub `isa CODE`; `class OBJECT { } class A { }`, `A->new isa OBJECT` and `isa main::OBJECT`; `ref(ARRAY->new)` of `class ARRAY` (3) | `y n y n y`; `yes no`; `ARRAY`: `isa` is true of a name that is the referent's reftype, whatever the class, and `ref` of a class named as one is that name. **17a prints `no` for `A->new isa OBJECT` today** | 17a, 17c | Refuse a class named as a reftype (D341), as D177 refuses `Object`; the refusal of `isa` of an unknown name no longer says perl gives false |
| T839 | `my $k; my %h = ($k, 1)` (10) | warns `Use of uninitialized value $k in list assignment`, and the key is `""` | 17c | A `HASH` representation's keys have every hash's faults (D341): undef, or a reference (D112) |

## Found by the review of step 17c's build

A reader who did not write the build, given it, the decisions and perl
(`briefs/step17c-build-review/FINDINGS.md`, 9 findings, its programs
beside it, 26 of them attacks that held; each statement here a row of
`briefs/claims17.py`). **It found no WRONG**, and no crash, sanitizer or
collector finding; what it found were the referee's misreadings, untrue
messages and holes in the checks. D342 answers them.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T840 | `my $r = [1, 2]`: `\$r->@*`, `\@{$r}`, `\$r->@[0, 1]` each into an array, counted; `\%$h`; `\@$s` of a blessed array (2) | `1`, `1`, `2`; the one reference is `$r` itself (`same`), and of a blessed array is the object (`1 Stack same`); only the slice is a list of a reference to each element (`SCALAR`) | 13b, 17c | Refused as before (D110), with a true message (D342): 13b said perl makes a list of a reference to each element, true of a slice alone. The whole forms stay refused (Stevan, D342(e)) |
| T841 | `$r isa UNIVERSAL`, `$r isa main::Row` of a `Row`, `qr/x/ isa Regexp`, `[] isa UNIVERSAL`, `$r isa Nope` (3) | `1 1 1 0 0`: perl's `isa` is true of UNIVERSAL for every object, and of a class's name written with `main::` | 17a | Refused as before, with true messages (D342): no more "perl gives false for any other name"; `Regexp` is named the class of `qr//`, not a reftype |

## Found proposing `bless` (step 18)

Run 2026-12-01 under perl 5.42.0, each a row of `briefs/claims17.py`:
what perl does with a package's blessed objects, for the proposal of
packages as classes, withdrawn for step 18c (D343; `PLAN-ARCHIVE.md`).

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T842 | `my $h = {}; my $o = bless $h, "P"`, then `ref $h` and `$o == $h` | `P same`: `bless` changes what everyone holding the reference sees (D19's objection) | 18 | Withdrawn (D343); was: `bless` takes only a reference made on the spot, `{ ... }`, `[ ... ]` or `sub { ... }`, which nothing else holds |
| T843 | An object of `P`, then `bless $o, "Q"` | `Q same`: re-blessing moves the object to another class under everyone holding it | 18 | Withdrawn (D343); was: impossible, by T842's way out |
| T844 | `Base::new` with one-argument `bless {@_}`, called as `Kid->new` where `Kid` inherits from `Base`; and `Kid::new` calling `$c->SUPER::new(%a)` with two-argument `bless {%a}, $c` (`T844-super`) | `Base Base`: one-argument `bless` uses the package it is written in, so the subclass's methods are never reached; `Kid`: the two-argument idiom needs no re-blessing | 18 | Withdrawn (D343); was: two arguments only |
| T845 | `bless {}, "C"` for a `class C`; a package whose `@ISA` names a `class`, calling an inherited method (`T845-isa-class`) | `Attempt to bless into a class`; `Cannot invoke method "m" on a non-instance` | 18 | Withdrawn (D343); was: both refused |
| T846 | `bless {@_}, ref($c) \|\| $c`, then `$p->new(...)` and `$cls->new(...)` with `$cls = "P"` | `2`, `3`: a class named by what a value holds | 18 | Withdrawn (D343); was: the class a literal name, `__PACKAGE__`, or the constructor's first parameter (as D323); not `ref($c) \|\| $c` (D173's line) |

## Found proposing step 18a

What perl 5.42.0 does with a program of several files, run 2026-12-02
with `-I` naming the modules' directory, for D344 and the proposal
(`PLAN.md`, "18a, the proposal").

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T847 | `use Geo::Point;` with `lib/Geo/Point.pm` there and no `-I`; `use lib 'lib'` run from another directory | `Can't locate Geo/Point.pm in @INC`, the list having no `.`; found from one directory and not from the other | 18a | D344.1: `-I`, none by default; `use lib` refused |
| T848 | `say "main starts"; use Geo::Point; use Util;` on lines 2 to 4, `Geo/Point.pm` using `Util` too, each module with a `say` at its top level; a class's method calling a lexically imported sub, and `__PACKAGE__` in it | `loading Util`, `loading Geo::Point`, `main starts`: each module's statements once, depth first, before the main file's first; the import is seen in the class; `Geo::Point`, and `main` in the main file | 18a | The loader's order; `use` at the top (D344.2) |
| T849 | `say "first"; if (0) { use Util; } use Util;`, `Util.pm` saying `body` | `body`, `first`: the `use` in a block that never runs loads it | 18a | Refused below a statement or in a block |
| T850 | `use M;` then `sub helper() { "h" }`, `M.pm` calling `main::helper()` at its top level | `Undefined subroutine &main::helper called at d/M.pm line 3.` | 18a | No module names `main::` (D344.3) |
| T851 | A module with no trailing `1;`; one without `use v5.42` ending `0;`; `use W 1.0;` | loads; `Z.pm did not return a true value`; `W does not define $W::VERSION--version check failed` | 18a | `1;` a statement; `use v5.42;` first in every file; a version refused |
| T852 | `Util.pm` saying `package Other; sub f`, then `Other::f()` and `Util::f()`; `X.pm` and `Y.pm` both `package X; sub f` | `1`, then `Undefined subroutine &Util::f`; `Subroutine f redefined at h/Y.pm line 3.` and `Y.pm`'s | 18a | A file's `package` is its name; a sub once |
| T853 | `Np.pm` with no `package`: `sub f`, `my $x = 5; sub g() { $x }`; the main file `f()`, `main::g()`, and its own `my $x` | `main's f from Np.pm`, `5`, `u`: the subs are `main`'s, the lexical the file's | 18a | A module's subs need a `package`; lexicals by file |
| T854 | `sub f` in `main` and in `package Q;`, `g` in `Q` calling `f()`; `package R { ... }`; a class in a file whose package is `Qq`, its method calling `helper()`; `P1::f;`, `P1::f . "y"`, `P1->f` for `sub f()` | `Q f`; `__PACKAGE__` is `R` in the block and `Q` after it; `Undefined subroutine &Kk::helper`; `x`, `xy`, `Too many arguments for subroutine 'P1::f' (got 1; expected 0)` | 18a | A bare call is its package's; T422 stands in a class; parentheses; no `Name->f` of a package |
| T855 | `main.pl` uses `Out`, which uses `In`, which says `die "boom"` at its top level; the same with `"boom\n"`; with `-In/` | `boom at n/In.pm line 4.`, then `Compilation failed in require at n/Out.pm line 3.`, `BEGIN failed--compilation aborted at n/Out.pm line 3.`, and the same two for `n/main.pl line 2.`; exit 255; the file named `n/In.pm` either way | 18a | The runtime keeps the chain of `use` while a module's statements run |
| T856 | A module's top level: an undef in `+`, a `warn`, `__FILE__`, `exit 3` | The two warnings name `n/In.pm line 3`; `n/In.pm 3`; exit 3 | 18a | perl's path for the file; `exit` exits |
| T857 | `-Iu/a -Iu/b`, an `M.pm` in each, `use M; use M;` | `a`: the first directory's, loaded once | 18a | The first `-I` that has it |
| T858 | `A.pm` uses `B`, `B.pm` uses `A` and says whether `A::f` is defined at its top level; main uses `A` | `B body; A::f is not defined`, `A body`, and `B::g()` later calls `A::f`: `10` | 18a | A cycle refused (D344.3) |
| T859 | `class Kid :isa(Base) { }` with no `use Base;`, `Base.pm` under `-I` | `Base loaded`, `hi`: `:isa` loads the file | 18a | Refused: a file names what it uses |
| T860 | `Imp.pm` with `sub import` and `sub unimport`, `use Imp; use Imp ();`; `class Foo` in `Imp.pm` and in `Foo.pm`, both used | `import: Imp` once, for the first `use`; `Cannot reopen existing class "Foo" at o/Foo.pm line 2.` | 18a | No sub or method named `import` or `unimport`; a class once |

## Found by the review of step 18a's proposal

An adversarial reader's (`briefs/step18a-review/`, each finding's files
and command there), every one rerun by the proposer, 2026-12-02.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T861 | `Geo.pm`: `package Geo; sub Point() { "Other" }`; `Geo/Point.pm`: `class Geo::Point`; `Other.pm`: `class Other`; main uses all three, `say Geo::Point->new->hi` | `Other hi`, in either order of `use`: the sub is called and its value names the class | 18a | Refused: a sub `N` of package `P` where the program has a class or role `P::N`, which is T407's refusal, the sub's whole name being `P::N` (D346(b)) |
| T862 | `use Loud; use open ':std', ':encoding(UTF-8)';`, `Loud.pm` printing `é`; the two lines the other way round; `use open` in a module alone | `é` from Loud as the byte E9 and from main as UTF-8; both UTF-8; main's UTF-8: the layer is on from where perl compiles the line, for every file | 18a | D345: `use open` in every file of a program or in none, above its first `use Name;` |
| T863 | main under `use open` writes `é` to a file; a sub of `Slurp.pm`, which has no `use open`, reads the line, and main reads it | `3`, `2`: `open()`'s layer is the file's the `open` is written in. And each pragma is its file's: a class without `use experimental 'class'` in a module is a syntax error, `é` without `use utf8` dies, `no warnings 'recursion'` in main does not quiet `Deep recursion on subroutine "Deep::down" at lib/Deep.pm line 3.` | 18a | T862's rule; every other pragma by file |
| T864 | `Counted.pm`: `my $count = 100; role Counted { method tick { ++$count } method where { __PACKAGE__, __FILE__, __LINE__ } method help { Helper::name() } method boom { die "boom" } }`; main has its own `my $count = 5` and `class Thing :does(Counted)` (the roles perl) | `101`, `5`, `Counted lib/Counted.pm 7`, `helper of Helper`, `boom at lib/Counted.pm line 9.` | 18a | A composed method keeps its role's file: lexicals, what it may name, its position; `__PACKAGE__` in a role is the role's name |
| T865 | A main file with `package App; sub f`, then `f()`, `App::f()`, `main::f()` | `f of App` twice, then `Undefined subroutine &main::f called at main.pl line 6.` | 18a | `main::f` is a sub of package `main`: refused in a file with a `package` line; T422's message names the file's package |
| T866 | `lib/Menu.pm` and `lib/Menu.pmc`; a `.pmc` alone in an earlier `-I`; a dangling symlink `Menu.pm` | `Menu.pmc lib/Menu.pm`: the `.pmc` is run and named as the `.pm`; the earlier directory's wins; the symlink is passed over | 18a | Refused: a `Name.pmc` in any `-I` directory up to the one with the `.pm`; "has it" is a regular file |
| T867 | `-I lib` with `lib/Menu.pm` and `lib/5.42.0/x86_64-linux/Menu.pm`; `@INC` printed | `Menu from lib/5.42.0/x86_64-linux`; `lib/5.42.0/x86_64-linux\|lib/5.42.0\|lib/x86_64-linux\|lib` | 18a | Refused: an `-I` directory holding a directory named for a perl version or an architecture |
| T868 | `lib/open.pm` of the program's, never named; main with D39's `use open` line, `use Menu;`, `say "é"`; the same with `strict.pm`, `warnings.pm`, `utf8.pm` | `Attempt to call undefined import method with arguments (":std" ...) via package "open"`, `my own Open module`, `Menu`, and `é` as one byte: `-I` comes before perl's own directories for perl's pragmas too | 18a | Refused: an `-I` directory holding, compared without case (a Mac's `Open.pm`, not run), a file the preamble loads; the list from a run of perl, in `names.ts` |
| T869 | `say __FILE__` and a `warn` in `Geo/Where.pm`, under `-I lib`, `-Ilib/`, `-I./lib`, `-Ilib//`, `-I lib/.`, `-I sub/../lib`, `-I.`, `-I./.` | `lib/Geo/Where.pm` for the first three; `lib//`, `lib/./`, `sub/../lib/` as written; `Where.pm` and `./Where.pm`: one leading `./` and one trailing slash are dropped | 18a | Refused: an `-I` that is `.`, begins `./` or ends in a slash; the rest joined as written |
| T870 | A module that reads a line of STDIN and dies, used through another; `die "bad input\n"` the same; a module that opens a file and dies; `use\n Empty\n\n ;` | Every line of the tail ends `, <STDIN> line 1.`, with the newline too; exit 25 after the `open`, errno's; the tail names the line of the `;` | 18a | The tail's lines made by the runtime's own suffix; 21b's rule for the status; the `use`'s position is its `;` |
| T871 | Modules ending `1;`, `0;`, `"ok";`, and one with `5;` in the middle | Quiet for the first three; `Useless use of a constant (5) in void context at lib/Five.pm line 2.` | 18a | A literal `1;` as a module's last statement is in, doing nothing; every other such statement refused as today |
| T872 | `Setup.pm` reads a line through `my $in` and writes through `my $out`, closing neither; main then `warn`s and reads the file; the same statements in one file | `main warns at main.pl line 3.` and `written by Setup`; in one file `main warns at single.pl line 6, <$in> line 1.` and the file empty: a module's lexicals end with its statements | 18a | A module's top-level variables that no sub names are let go when its statements end, and a handle one held is closed at the next collection, before the next `open` (D346(e)); a read handle let go so is D279's fault in a later message with no newline, as at a block's end |
| T873 | A module with `package main { sub helper ... sub Util() { "Other" } }` and `package UNIVERSAL { sub describe ... }` | `Sneak's helper`, `Other hi` for `Util->new->hi`, `any object` for a method no class has | 18a | A package's name, wherever written, by the rule for a module's: capitals, not `main`, not one perl holds |
| T874 | `class Shape { sub make($class) { $class->new } }`, `Shape::make("Other")->name`, `Shape::name(Shape->new)` | `other`, `shape` | 18a | `Name::f(...)` and `\&Name::f` are of a package's subs alone; T411 stands for a class's |
| T875 | `B.pm` a symlink to `A.pm`, both used; `__PACKAGE__->m` in a class sub called through a subclass; `__PACKAGE__ => 1`, `$h{__PACKAGE__}`; `return` at a module's top level | The body twice; the declaring class's; the string `__PACKAGE__` both times; `Early 1`, and the program goes on | 18a | Once by name; `__PACKAGE__->m` refused (D346(c)); before `=>` and alone in a subscript a string, as `__FILE__` is; `return` there refused still |

## Found by the review of step 18a's build

An independent reader's (`briefs/step18a-build-review/`), about 330
programs held to perl, 2026-12-02; each rerun by the builder.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T876 | Under `package Mm;`: `class Kk`, `class Other`, `sub Kk() { "Other" }`, then `Kk->new->hi` and `Kk->cm`; the same in a `package Pp { }` block and in a module; `$o isa Third` with a sub `Third`; `$o does Rr` with a sub `Rr` (the roles perl) | `hi from Other`, `Other cm of Other`; `isa Third`; `does not Rr`: in the package the bare name is a call of the package's sub | 18a | Refused: a package's sub whose plain name is a class's or a role's. T407 compared whole names, and the sub's is `Mm::Kk` |
| T877 | `-I lib` with `lib/Encode/ConfigLocal.pm`, `lib/Log/Agent.pm` or `lib/strict.pmc`, each printing its name; the program D39's `use open` line and a `say` | Each is loaded, before `main`: Encode::Config and Storable try the first two and `%INC` never showed them, and a `.pmc` is run for any `.pm` | 18a | The two join the list of the preamble's files, with `Errno.pm`, `Config.pm` and `File/Glob.pm`, which constructs refused today look for; each file's `.pmc` is refused as the file is |
| T878 | `M0.pm` to `M999.pm`, each using the next, and `use M0;` | `Too many nested BEGIN blocks, maximum of 1000 allowed at lib/M999.pm line 1.`, and the tail; 999 deep runs | 18a | Refused: the thousandth `use` inside a `use` |

## Found by the fuzzer of modules

`briefs/fuzz/modgen.py` and `modrun.py`, 2026-12-02: programs of several
files, generated and mutated, held to perl. Each reduced and rerun by
hand.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T879 | `main.pl`: `use Early; package App; use Bare;`; `Early.pm` and `Bare.pm`, neither with a package line, each `say __PACKAGE__`; `Bare.pm` calling a bare `helper()` | `Early: main`, `Bare: App`, and `Undefined subroutine &App::helper called at lib/Bare.pm`: a module with no package line is compiled in the package of the `use` that first loads it, the using file's when the line stands below its package line | 18a | Refused: `__PACKAGE__` at the top level of a module with no package line (in a class, a role or a package block it is theirs). A bare call there was refused already, the module naming nothing of the main file's |
| T880 | `R.pm`: `my $count = 14; role R { field $rk = 9; method m($x) { $count = $count + $rk; $count } }`; main: `class Impl { field $z = 1; } class Thing :isa(Impl) :does(R) { }`, `Thing->new->m(1)`; the same with `:does(Q, R)` for a role `Q` with a field; with `field $rk = $count` (the roles perl) | `Variable "$count" is not available at main.pl line 5.`, `Use of uninitialized value $count in addition (+)`, and `9` where one file gives `23`. With the role's fields first in the class (`:does(R, Q)`, no parent's fields, the class's own after), `23`; with no field in the role, `15`; read through a sub of the role's file, `23`; all in one file, `23` | 18a | Refused: a class that does a role of another file whose fields stand after others in it, where the role's code reads a variable of its file. The roles perl compiles the role's code again when its fields' places move, and the role's file has been loaded and left by then. Refused by decision, a bad use of a role, and the roles perl is left as it is (D348) |

## Found proposing step 18d

Each run under perl 5.42.0 with `t/oracle/importer.pm` on 2026-12-02.

| | The program | perl 5.42 | Step | What it constrains |
|---|---|---|---|---|
| T881 | `use Test qw(ok);` then `sub ok ($a, $b) { say "mine" }` and `ok(1, "which")`; the same with `method ok` in a class of the file and a bare `ok(...)` in another method; with `sub ok` in a `package Q { }` block and `Q::ok(1, 2)`; and `sub ok` above the `use` | `Subroutine ok redefined`, `mine`, and no `main::ok`: the sub is a new body of the lexical, in this file alone, `Test::ok` as it was; `Cannot invoke method "ok" on a non-instance`; `Undefined subroutine &Q::ok called`; above the `use`, the import is the one called, silently | 18d | No sub or method of a file has the name of one of its imports (D350) |
| T882 | `sub h :export($x) { "h" }` in a module, no blank before the bracket; the same with `$x` read in the body | `Invalid CODE attribute: export($x)`; `Global symbol "$x" requires explicit package name`: the bracket is the attribute's argument and the sub has no signature | 18d | `:export` and a bracket hard against it refused |
| T883 | `Two.pm`: `package Two; sub a :export { } package Three; sub b :export { }`; `use Two qw(a);`, and `Three->import('b')` in a `BEGIN`; a module with nothing marked, `use Plain qw(f);` | `use Two` asks `Two` alone, and `b` comes only by the `BEGIN`; `Attempt to call undefined import method with arguments ("f") via package "Plain" (Perhaps you forgot to load the package?)`, a warning, and the program runs | 18d | `:export` in the file's own package; a name not marked refused |
| T884 | A module exporting `say`, `length` and `uc`, each imported and called | `Bi::say hello`, `99`, `Bi::uc`: a lexical sub is called in place of perl's own word | 18d | Refused before: a sub may not have one of perl's names |
| T885 | `{ use Test qw(ok); ok(1, "in block"); } ok(1, "outside");`; `sub helper { ok(1, "x") }` above `use Test qw(ok);`; `Re.pm` importing `ok`, main using `Re` and calling `ok` | `ok 1 - in block` then `Undefined subroutine &main::ok called`, as it runs, for each: an import is from its line to the end of its block or file, and its file's alone | 18d | `use` at the top (D344.2), so a file is the scope; a name not imported is no sub of the program |
| T886 | `use Test qw(ok);` then `main->can('ok')`, `defined &main::ok`, `$obj->ok(...)` on an object of a class of the file, `C->can('ok')` | `cannot`, not defined, `Can't locate object method "ok" via package "C"`, not a method | 18d | Nothing to build: `can` is cut, and a method is its class's |
| T887 | A lowercase attribute handled by `MODIFY_CODE_ATTRIBUTES` alone | `CODE package attribute may clash with future reserved word: export`, a warning at each sub | 18d | The referee takes `export` out before `attributes.pm` sees it (D350) |

## Found by the review of step 18d's proposal

`briefs/step18d-review/`, each rerun by the proposer.

| | The program | perl 5.42 | Step | What it constrains |
|---|---|---|---|---|
| T888 | `package Q { sub _($t) { "Q::_ $t" } sub g($t) { _($t) } }`, `Q::g(1)`, `Q::_(2)`; `U.pm` with `sub _ :export` alone, `use U qw(_); say _(1);` | `Q::_ 1`, then `Undefined subroutine &Q::_ called`: `_` is `main::_` whatever package it is written in, as `ENV` and `STDIN` are; `Attempt to call undefined import method with arguments ("_") via package "U"` and `U::_ 1`, the sub being main's | 18a, 18d | No sub is called `_` (it was WRONG at 18a: the language printed `Q::_ 2`) |
| T889 | `A.pm` using the program's own `B.pm` and marking a sub `:export` | With the referee as first written: `Undefined subroutine &B::svref_2object called at t/oracle/importer.pm`, its `require B` having found the program's `B.pm` under `-I` | 18d | The referee loads no module with a capital in its name as the program compiles |
| T890 | `Test.pm`: `sub Point :export () { "Other" }`; main: `use Test qw(Point); class Point { ... } class Other { ... }`, `Point->new->hi`, `$p isa Point` | `Other hi`, and false for a real `Point`: the import is called for the bare name | 18d | Refused already, program-wide: no sub of any package has a class's name (T407, T876) |

## Found proposing step 20

Run 2026-12-03 under perl 5.42.0; each row is in `briefs/claims20.py`.
Numbered from T891. The way out is the proposal's (`PLAN.md`, step 20),
not yet agreed.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T891 | `my ($a, $b, $c) = split /,/, "a,b,,,";` and `my @r = split /,/, "a,b,,,";`; `my ($p, $q, $r) = split //, "ab";`; the same with a limit of 0 | `$c` is the empty string, `@r` has 2: assigned to a list of N scalars, `split` is given a limit of N + 1, so the trailing empty fields are kept; `$r` too; 0 is replaced as no limit is. Elements and `undef` count as scalars; an array among the targets, or anything round the `split` (`reverse`), and there is no such limit | 20 | Agree: N + 1, worked out as the program compiles |
| T892 | `split /^/, "a\nb\nc"`; `split /^ /x`; `split /^a/, "a\na\nb"`; `split /^\|,/` | `("a\n", "b\n", "c")`; the same; `("", "\na\nb")`; `("a\nb", "c")`: a pattern that is `^` alone is `^` under `/m`, and no other | 20 | Agree |
| T893 | `split ' ', "  a b  c "`; `split "\x20"`, `split q( )`; `split / /, " a b"`, `split m{ }` | `("a", "b", "c")`; leading blanks skipped for the first two as well; `("", "a", "b")` for the last two: a string of one space, however written, is awk's way, splitting on `\s+` with leading blanks dropped, and the pattern of one space is not. Awk's way splits on U+00A0, U+2028 and U+0085 too, and keeps a trailing empty field under `-1` | 20 | Agree: a string literal of one space |
| T894 | `split /\|a/, "xaby"`; `split /x*/, "axxb"`; `split /(b*)/, "abbbc"`, against `"abbbc" =~ /(b*)/g` | `("x", "", "b", "y")`; `("a", "b")`; `("a", "bbb", "c")`, where the list `/g` finds `("", "bbb", "", "")`: in `split` a match of no length is never where the field begins, and the matcher backtracks to find a longer one there | 20 | Agree: each search's start is where an empty match is refused (the matcher's `notempty`) |
| T895 | `split /(,)(x)?/, "a,b,"`; `split /(x)/, "x"`; `split //, "abc", -1`; `split /,/, ",a"` | `("a", ",", undef, "b", ",")`: trailing empty fields go, and an undef from a group with them; `("", "x")`; `("a", "b", "c", "")`; `("", "a")` | 20 | Agree |
| T896 | `$s =~ s/x/y/` that finds nothing, where one value and where a list is wanted; `"abc" =~ tr/x//`; `$s =~ s/z/X/r` | the empty string, a boolean (`is_bool`), and `("")`; `0`, an integer; the string unchanged: `s///` is false for none where `tr` is 0, and in a list either is one value | 20 | Agree |
| T897 | `"baaac" =~ s/a*/x/g`; `"ab" =~ s/x*\|a/-/g`; `"a\n" =~ s/$/</g`; `"aaa" =~ s/a*?/-/g` | `xbxxcx`; `---b-`; `a<` newline `<`; seven dashes: the matches of a list `/g` (T544), each replaced | 20 | Agree: one loop for both |
| T898 | `s/(a)(x)?b/[$1][$2]/`; `s/(a)/[$2]/`; `"zz" =~ /(z)/;` then `s/b/[$1]/`; `s/(a)/$10/`; `s/(a)/\1/` | `[a][]`, `[]b`, `a[]`, `b`, each with `Use of uninitialized value`: a group past the pattern's, or one that took no part, is undef, and never the last match's; `ab`, and `\1 better written as $1` | 20 | A group that took no part is undef, which a string faults on; `$N` past the pattern's groups, `$10` and up, and `\1` refused |
| T899 | `s/(a)/ "x" =~ s{(x)}{y}r . $1 /e` on `"ab"`; the same with `my $t = "b"; $t =~ m{(b)}; $1`; `s/(a)/f() . $1/e` where `f` matches | `yxb` and `bb`: a match inside the replacement's code changes `$1` for the rest of it; `ab`: a sub's match is undone when it returns | 20 | Refuse a match, substitution, `split` or `tr` in an `/e` replacement; calls are fine |
| T900 | `$s =~ s/a/$s/g` on `"aaa"`; `s/X/g()/e` where `g` returns `$s`; a sub that dies on the second of three matches under `/ge`, in a `try`; `s/a/($s = "q")/e` and `/ge` | `aaaaaaaaa`; `aaXaa`; the string unchanged: the target keeps its old value until the substitution is done, and is assigned once; `qaa` and `qqq` | 20 | Agree with the first three: the place is stored once, at the end; refuse a replacement that can change the place (D76) |
| T901 | `s'a'$x'`; `s{a}{ {X} }` | `$xbc`: no interpolation between single quotes; ` {X} bc`: the blanks and the balanced braces are the replacement's | 20 | Only `/` and the brackets (D227's rule); agree with the second |
| T902 | `my $x = "q"; tr/$x/QX/` on `"a\$x"`; `tr/@/A/`; `tr/./X/`; `tr/\d/X/` | `aQX`: `tr` interpolates nothing, `$` and `x` are two characters; `aAb`; the dot is a dot; `Unrecognized escape \d passed through`, and nothing changed | 20 | Refuse an unescaped `$` or `@` in a list, and an escape perl does not know |
| T903 | `tr/a-z/XY/c` on `"a1!b"`; `tr/a-z/_/c`; `tr/a-z/_/cs` on `"a12b"`; `tr/a-zA-Z//cd` | `aYYb`: under `/c` each character maps by its place in the complement, so only U+0000 is `X`; `a__b`; `a_b`; `ab` | 20 | Agree with a replacement of at most one character under `/c`; refuse a longer one |
| T904 | `"abcabc" =~ tr/a//` and `tr/a/a/`; `tr/a//s` and `tr/a//d` on a variable; `"abcabc" =~ tr/a/b/` | `2` and `2`, on a constant; `2 abb` and `2 bcbc`: an empty replacement copies the search list, but `/s` and `/d` still change the string; `Can't modify constant item in transliteration (tr///)` | 20 | A count (an empty replacement, no `/d`, no `/s`) takes any value; every other `tr` needs a place, or `/r` |
| T905 | `my $x = "a"; say $x, ($x =~ s/a/b/);`; `say $s . ($s =~ tr/a/b/);`; `my $n = ($s =~ tr/a/b/) . $s;` | `b1`; `b1`; `1b`: perl reads `$x` and `$s` when the operator runs, after the change | 20 | Refuse, as D76 refuses a later part that changes what an earlier part names; the last agrees and is taken |
| T906 | `for my $v (@a) { $a[0] =~ s/x/y/; say $v }` on `("x")`, and with `s/z/y/`; `for (@a) { s/a/b/ }`; `for ("abc") { s/a/b/ }` | `y`: the loop's variable is the element; `x`; `@a` changed; `Modification of a read-only value attempted` | 20 | The fault of D80 when a substitution is made, none when nothing changes; `$_` and a loop's variable stay read-only (D17) |
| T907 | `tr/abc/c/`; `tr/a-cb/xyzw/`; `tr/a-/x/`, `tr/-a/xy/`; `tr/abc/xy/d`; `tr/a/xyz/`; `tr/z-a//`; `tr/a-c/A-C/rd` | `ccc`: the last of a short replacement repeats; `xyz`: a character twice takes its first; `-` first or last is itself; `xy`: under `/d` those past the replacement go; then a warning that the replacement is longer; `Invalid range "z-a"`, a death; `Useless use of /d modifier` | 20 | Agree with the first four; refuse the last three |
| T908 | `split /,/, "a,b,c", "2.7"`, and `2.7`, `1.0`, `-2`, `99999999999999999999`; `"x"` | `a\|b,c` twice, `a,b,c`, `a\|b\|c`, `a\|b`, in silence; `Argument "x" isn't numeric` | 20 | Fault on a limit that is not an Int |
| T909 | `my $r = qr/(a)\1/;` then `"baa" =~ /(b)$r/` and `"bab" =~ /(b)$r/`; `"" . qr/abc/`, `ref(qr/abc/)`, `"" . qr/a b/xi` | no, yes: a `qr` goes into a pattern as text, so its `\1` is the outer pattern's first group, `(b)`; `(?^u:abc)`, `Regexp`, `(?^uix:a b)` | 20d | A `qr` inside a pattern is not a program run inside another: its groups and backreferences are renumbered as text would be, or refused |

## Found by the review of step 20's proposal

`briefs/step20-review/`: two readers who did not write the proposal, one
on `split` and `tr` (`FINDINGS-split-tr.md`, the `st-*` programs and
models), one on `s///` (`FINDINGS-subst.md`, `ss-*`). Each finding rerun
by the proposer under perl 5.42.0 on 2026-12-03; each row is in
`briefs/claims20.py`. The way out is the amended proposal's, not yet
agreed.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T910 | `my $s = "caf\xe9!"; $s =~ tr/\x{2022}\x{e9}/\x{100}/;`, and the same after `utf8::upgrade($s)`; `"ab" =~ tr/ab/x\x{100}/s` on a variable, as bytes and upgraded | `caf` U+0100 U+0080, the `!` written over; upgraded, `caf` U+0100 `!`. U+0100 alone; upgraded, `x` U+0100: perl 5.42's answer goes by how it holds the string, when a `tr` without `/c` makes a character below U+0100 one past U+00FF (two bugs of `doop.c`) | 20 | Refuse every `tr` without `/c` that crosses so (a string has no past, D24): blunter than the bug, since `tr/\x{e9}/\x{100}/` alone is answered one way |
| T911 | `my $x = 1/3; $x =~ tr/z/y/; say $x * 3;`; `tr/0-9/0-9/` on the same; `tr/z//d`; `tr/z/y/r`; `for my $v (@a) { $a[0] =~ tr/z/y/; ... }` | `0.999999999999999`; `1`; `0.999999999999999` for the rest: a `tr` that is not perl's identical one makes the place a string, whether or not a character changed, and an identical one never touches it | 20 | Agree: such a `tr` stores its string always; refuse a non-empty replacement that maps every character to itself |
| T912 | `my $n = split /(\d)?\d/, "x1";` against the list of the same; `say "true" if split /(a)?./, "a";` | `2` against a list of 1; `true`, the list being empty: perl's count takes a group a quantifier gave back for one that holds something | 20 | Refuse a `split` with a capturing group where one value is wanted |
| T913 | `tr/a-z/_/cd` on `"a1!b"`, and on `"a1!b\0"` | `ab`; `ab_`: under `/cd` only the complement's first character, U+0000, becomes `_`, and every other is deleted | 20 | Refuse `/c` and `/d` with a replacement that is not empty |
| T914 | `split /,(a*)/, "x,"`; `split /,()/, "a,b,"`; `split /(,)()/, "a,"` | `("x")`; `("a", "", "b")`; `("a", ",")`: a trailing capture that is the empty string goes as an empty field does | 20 | Agree: every trailing value that is empty or undef goes |
| T915 | `split /(?:^)/, "a\nb\nc"`; `split m{ (?: ^ ) }x`; `split /(^)/`; `split /^^/` | 3 fields, 3, 1, 1: perl reads a pattern whose program is `^` and nothing more as `^` under `/m`, however it is written | 20 | Agree, on the parsed pattern |
| T916 | `my ($x, $y) = split /,/, "a,,,", 1 - 1;`, and with `-0`; with a variable that holds 0 | `$y` is `""` twice: a limit perl folds to 0 is 0 for the unseen limit; undef for the variable | 20 | Refuse a limit made of constants that is not a number written out |
| T917 | `tr/a\x2dz/X/` and `tr/a\-z/X/` on `"b-z"` | `bXX` both: only a `-` written as itself makes a range | 20 | Agree |
| T918 | `for ("aa") { my $s = "x4"; say $s =~ tr/a// ** 2 ? "y" : "n"; }` | `y`: `**` binds tighter, so `$_` is counted, raised and matched against `$s` as a pattern | 20 | T561's refusal after `tr` and `s` too |
| T919 | `my ($x, $y, $z) = (split(/,/, "a,,,"), "z");`; `(split /,/, "a,,,")[0, 1]`; `@h{"a", "b"} = split ...`; `((split ...))` | `$y` is `z`; undef; undef; `""`: the unseen limit only when the right side is the `split` itself, in any brackets, and the left a list of scalars | 20 | Agree |
| T920 | `tr/\Ua/X/` on `"aA"`; `tr/a-c-e/X/` | `XA`, warning `Unrecognized escape \U passed through`; `Ambiguous range in transliteration operator`, a death | 20 | Refuse the case escapes in a list, and a `-` hard after a range unless it is last |
| T921 | `$s =~ tr/a/b/r;`, `$s =~ s/a/X/r;`, `split /,/, $s;` as statements | each warned of: `Useless use of non-destructive ... in void context`, `Useless use of split in void context` | 20 | Refuse, as any statement that only has a value |
| T922 | `tr/a//d`, `tr/abc//d`, `tr///d` | `2 bcbc`, `6` and the empty string, `0 abc`: under `/d` an empty replacement deletes; perl warns of `/d` only with a written replacement as long as the search list | 20 | Agree |
| T923 | `my $n = split /(,)/, "a,b";`; with `/(,)(x)?/` | `3`; `4`: the count is of the list's values, captures among them | 20 | Agree (and T912) |
| T924 | `split ' ', "  a b ", 1`; `split ' ', "   ", -1` and `1`; `split /\s+/, "  a b ", 1` | `("a b ")`; `()` twice; `("  a b ")`: awk's way drops the leading blanks before the limit counts | 20 | Agree |
| T925 | `tr/ab/x/ds` on `"aba"` and on `"aqa"` | `x`; `xqx`: under `/s` a deleted character does not end a run, and one left alone does | 20 | Agree |
| T926 | `s{(.)}{push(@f, sub { $1 }) ? "x" : "y"}ge` on `"ab"`, then each sub called; then one called inside `s{(q)}{$f[0]->()}e` | `xx`, `b,b`, `q`: a sub made in a replacement reads `$1` when it is called, from the match current then | 20 | Refuse `sub { }` in an `/e` replacement |
| T927 | `my $z = 1/3; my $r = $z =~ s/z/y/r; say $r * 3;`; `0.1 + 0.2` the same, then `== 0.3`; with a match; `s///` without `/r` that finds nothing | `1`; `not`; `same`; `1`: under `/r` with no match the value is the left side's as it is, a number still | 20 | Agree |
| T928 | `$a[$i] =~ s/x/$i++/e` with `$i` 0; `$h{$k} =~ s/x/($k = "b")/e`; `$b[at()] =~ s/x/y/` | `0 x 1`; `b x b`; `x y 1`, `at` called once: the place is worked out once, before the first match | 20 | Agree, and say so |
| T929 | `s{a}{$h\{k\}}` with `%h` and `$h`; `s[a][$x\[0\]]`; `s(a)($h\{k\})` | `V`, the element; `E`; `S{k}`: perl takes the backslash off a bracket of the replacement's own delimiter before it interpolates (T278) | 20 | Refuse that backslash, as D131 does in `qq` |
| T930 | `s/x/'\/'/e`; `s{x}{'\}'}e`; `s/x/'a\\b'/e` | `a/b`; `a}b`; `aa\bb`: in an `/e` the backslash before the delimiter goes before the code is read, and every other stays | 20 | Agree |
| T931 | `s/(a)/[$1[0]]/`, `[$1{k}]`; `[${1}[0]]` | `[]b` twice, with `Use of uninitialized value $1[0]`: the elements of `@1` and `%1`; `[a[0]]b` | 20 | Refuse `[`, `{`, `->[` and `->{` hard after `$1` to `$9` and `$&` (as T689 for `$!`) |
| T932 | `s/(a)/[$0]/` | `[` the program's name `]b` | 20 | Refuse `$0` and `${0}` in a replacement |
| T933 | `s/(a)(b)/[\2\1]/` | `[ba]`, with `\2 better written as $2`: a string's `"\2"` is a character, a replacement's a group | 20 | Refuse `\1` to `\9` |
| T934 | `s/(a)/$1 = "x"/e` | `Modification of a read-only value attempted`, a death | 20 | `$1` and its kin read-only: a change refused |
| T935 | `$s !~ s/a/X/` and `$t !~ tr/a/b/` on `"abc"`; with `/r` | `[] Xbc` and `[] bbc`: the change is made and its count turned round; with `/r`, `Using !~ with s///r doesn't make sense` | 20 | Refuse `!~` with `s` and `tr` |
| T936 | `s{x}{ "}" }e` | `Can't find string terminator '"'`: the end of a bracketed replacement is found by counting brackets in the raw text, quotes and comments unseen | 20 | Agree: found as perl finds it, then read |
| T937 | `$x =~ s{a}#X#;`, newline, `{ say "hi" };`; `s{a} # c`, newline, `{b}` | `hi` then `Xbc`: a `#` hard after the pattern's bracket is the replacement's delimiter; after a blank, a comment, `bbc` | 20 | Refuse a `#` between the two parts |
| T938 | `1 while $n =~ s/^(\d+)(\d{3})/$1,$2/;`, `"x" =~ /x/;`, `0 while 0;`; `2 while ...` | `1,234,567` and nothing on stderr: perl does not warn of 0 or 1, or of a lone match, as a statement's value; it warns of 2 | 10, 19 | The refusal "this statement only has a value ... perl warns that it is useless" says what perl does not for these; its words, or `1 while COND;`, are Stevan's to say |

## Found building step 20b

Run 2026-12-03 under perl 5.42.0; the row is in `briefs/claims20.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T939 | `for ("q,r") { my @f = split "," . "", $s; say "@f"; }` with `$s` `"a,b"`; `split "" . "-", "x-y"` | `a b`; `x y`: split's first argument is an expression, and a string with more after it is the pattern the whole makes as the program runs. A build that reads the string alone as the pattern splits `$_`, `q,r`, and joins its count | 20b | Refuse anything but a comma, or the end, after split's pattern (found writing 20b's refusals, before any program met it) |

## Found building step 20c

Run 2026-12-03 under perl 5.42.0; the row is in `briefs/claims20.py`.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T940 | `my $n = $s =~ tr/a// / 2;` with `$s` `"aaaa"`; `say $e =~ s/a/4/er / 2;` | `2`; `2`: after a `tr`, and after an `s///` whose `/e` code ends at its delimiter, a slash is a division. 20a's lexer did not count a `tr` as a value, and refused the first as a pattern that never ends | 20a, 20c | A slash after either is a division (D364; found building 20c, never WRONG: a refusal with false words) |

## Found proposing step 25

Run under perl 5.42.0 on 2026-12-03.

| | The program | perl 5.42 | Step | What it constrains |
|---|---|---|---|---|
| T941 | `sub f($a, $b = $a --> 3) { "$a $b" } say f(5);`; with a class, `sub f($a, $b = $a --> Point->max)` | `4 1`: a default, `$a-- > 3`; `4 [1]` and `1 []` | 25 | Perl 6's `-->` in a signature is Perl already; a return's type is `returns T` after the signature, which perl allows nothing to follow but a brace |

## Found by the review of step 25's proposal

`briefs/step25-review/`, each rerun by the proposer. None is a WRONG at step 25; each is one at step 26, where a test is removed on the checker's word.

| | The program | perl 5.42, of the erasure | Step | What it constrains |
|---|---|---|---|---|
| T942 | `my Int $first = peek(); my Int $n = 5; sub peek() returns Int { return $n; }`, `say defined($first) ? ... ` | `first is undef`: a named sub sees a file's `my` before it has run | 25 | A typed variable of the file read in a named sub or a method is tested there, as an `Any` is; "has an initialiser" is not "is initialised" |
| T943 | `sub h() returns Int { return 7 } my (Int $p, Int $q) = h();`; `sub f() returns Int { my @l = (1, "two", 3); return @l } for my Int $i (f()) { say $i }`; `($x, $y) = (7); ($x) = ();` | `$q` undef; `1`, `two`, `3`; `$y` and `$x` undef | 25 | Each typed target of a list assignment and each binding of a typed loop variable is tested, a missing value being undef; a `returns` sub returns one value wherever it is called |
| T944 | `sub f($x)`, newline, `returns`, newline, `Int`, newline, `{ $x }`, then `die "stop"` on line 10 | `stop at ... line 10.` with the newlines kept, `line 7.` with each made a blank | 25 | The erasure keeps a newline; a type has no comment in it |
| T945 | `class Point { ... } my Point $p; $p = Point->new(n => 3);`; `my Point $p = make();` with `make` returning 7; `my Point ($a1, $b1) = (...)`; `my Point $p = 3; ... class Point { field $n ... }` below it | `undef` then `3`; `carried on: 7`; `3`; nothing, and exit 139, a signal (the roles perl says `No such class Point`) | 25 | `my CLASS $x` is Perl, and the step makes it a refusal or a fault: rows of `DIFFERENCES.md`; perl's list form is refused; a class's name is erased as any type is; no check reads perl's words on an unerased file |
| T946 | `package Int { sub parse($s) { return int($s) } } my Int $x = Int::parse("5"); say $x; for my Int $i (1, 2) { say $i }`, unerased | `5`, `1`, `2` | 25 | A package is not named for a type either; a sub, a method or a key may be |
| T947 | `my Num $big = 1e20; my Int $n = int($big); say $n;`, `int(-9223372036854775808.0)`, `abs(-1e19)` | `1e+20`, `-9.22337203685478e+18`, `1e+19`: floats | 25 | `int` and `abs` are `Num`; a `Num` reaching an `Int` is tested and not refused, there being no other way to write it |
| T948 | `my %h = (k => "abc"); my Int $u = length($h{zz});` | `$u` is undef | 25 | A row's result may turn on its argument's type: `length` is an `Int` of what cannot be undef, and a `Maybe[Int]` otherwise |
| T949 | `my Num $x = 0.05; chop($x);`; `my Int $n = 512; substr($n, 0, 1, "x");`; `my Bool $t = true; $t++;`; `my Maybe[Int] $fh = undef; open($fh, '<', ...)` | `$x` is the true string `0.0`; `x12`; `2`; `ref` gives `GLOB` | 25 | A typed variable is written by `=`, `OP=`, `++`, `--` and the builtins whose row says what they write, each checked as an assignment of that; by nothing else |
| T950 | `my Int $q = 1000000000000000; $q /= 1; say $q;`, and `**=`, `.=`, `x=`, `-= 1.5`, `\|\|= "str"`, `//= 2.5` | `1000000000000000` (here D36's fault, the variable holding a Num), `4`, `5a`, `55`, `5.5`, `str`, `2.5` | 25 | `$v OP= e` is checked as `$v = $v OP e` |
| T951 | `sub nothing() returns Int { return; }`, `sub empty() returns Int { }`, `sub last_is_a_my() returns Int { my $s = "str"; }`, `sub pair() returns Int { return (1.5, 2); } my (Int $a4) = pair();` | undef, undef, `str`, `1.5` | 25 | In a `returns` sub every `return` has one value, checked; a last statement that is an expression is a return of it; reaching the end otherwise is a type's fault |
| T952 | `sub f(Int $n) ...; my $g = \&f; $g->("str")`; `sub three(Int $n, Num $x, Num $z = 0)`, `three(@e, 2.5, 1.5)` with `@e` empty; `Point->new(@args)` with `field Int $n :param`; `$p->add(0.25)` | `f got str`; `n=2.5 x=1.5 z=0`; `7.5`; `7.75` | 25 | A parameter is tested in the sub as it is entered, and a `:param` field as the object is made, whoever calls |
| T953 | `my Int $pw = $two ** $fifty;`; `$flag && 5` with `$flag` false; `srand(0)`; `open` of a missing file; `+"1e15"`; `<STDIN>` at the end | a float (D36's fault here); the false Bool; `0 but true`; undef; the string; undef | 25 | `**`, `/` and unary minus are `Num`; `&&`, `\|\|` and `//` give an operand, so a join; no row is a guess: each is read from the runtime and held by running it |
| T954 | `class Box { field $n :param; method r() { return \$n; } }`, `$$r = "str"`; `sub g($n) { my $q = \$n; $$q = "str"; return $n; }`; `class Stack :repr(ARRAY)`, `ref`, `reftype`, `blessed` of an instance | `str`, `str`; `Stack ARRAY Stack` | 25 | Q6's refusal is of a typed field and parameter too; a class's name is tested as `isa` is, not by a tag |
| T955 | `my $n = 512; $n =~ s/5/7/;`, `my $q = 0.5; $q =~ tr/5/0/; say $q ? ...`; `my $miss = ($s =~ s/x/y/);`, `is_bool` of it, `$miss + 0`; `($s =~ s/,/;/g)`, `($s =~ tr/a-c//)`, `split(/;/, $s)` where one value is wanted | a string, true as `0.0`; a Bool, `0`; `2`, `3`, `3` | 25, after 20 | `s///` and a changing `tr` write a string to their place, whatever was there; `s///` gives an Int or the false Bool, so `Any`; `s///r` with no match gives its subject untouched, so the join of `Str` and the subject's type |

## Found by the review of step 25a's build

`briefs/step25a-review/`, rerun by the builder. A hole, not a WRONG: the program printed what perl prints, with a value outside its type in a typed variable and nothing said.

| | The program | perl 5.42, of the erasure | Step | What it constrains |
|---|---|---|---|---|
| T956 | `my Maybe[Int] $m; $m->[0] = 1; my Int $n = $m // 0; say ref($n);`; and `$m->{k} = 1`, `push @$m, 1`, `@$m = (1, 2)`, `$$m = 5`, `%$m = (a => 1)`, through a `my`, a parameter and a field | `ARRAY`: a store through an undef variable makes the container and puts a reference to it in the variable | 25a | A store through a variable is a write of it that no node of the tree is: the variable is tested where the runtime makes the container, the one place every such store comes to. Under `CURLY_TYPE_CHECK_ALL` it was `internal: the compiler proved $n Int, and it holds an ArrayRef` |

## Found by the review of step 25b's proposal

`briefs/step25b/review/`, each rerun by the proposer under perl and the compiler as it is, which agree on every one. Nothing of 25b was built: each is what the first text would have got wrong.

| | The program | perl 5.42 | Step | What it constrains |
|---|---|---|---|---|
| T957 | `sub risky { die "no\n" } my %count; my @a; try { $count{k} += risky(); } catch ($e) { } try { $a[0] += risky(); } catch ($e) { }`, then `exists $count{k}`, `defined $count{k}`, `scalar(@a)`; and `$count{$_}++ for qw(a b a);` | there, undef, `1`: `OP=`, `.=`, `//=` and `++` make the element, undef, before the right side runs, and a `die` caught leaves it; `=` does not. `a=2 b=1` | 25b | An element of a typed container is of its type or undef: no stamp can keep undef out without stopping `$count{$k}++` |
| T958 | `my @a = (1); my $c = 1; my $x = $c ? $a[5] : 0; my $y = $a[5] \|\| $a[6];` | both undef | 25b | A read of an element is a `Maybe[T]`: called a `T`, it goes through `?:` and `\|\|` as proven and leaves undef in an `Int` |
| T959 | `f(); my @a; say "after my: @a"; sub f { push @a, "x"; }` | `after my: x`: the `my` does not empty a file's array, which a named sub reached first | 25b | A container is stamped as its block is made, not at its `my` (T942's fact, of a container) |
| T960 | `my $e = [1, 2, 3]; show($e); say total($e);` with `show` wanting `ArrayRef[Str]` and `total` `ArrayRef[Int]`, and the other order; `my $none = [];` the same; `halve($v)` storing `$xs->[0] / 2` through an `ArrayRef[Num]` after `count($v)` took it as `ArrayRef[Int]` | `1 2 3`, `6`, either order; `2`, `1.5 4` | 25b | Stamping a container where a typed place first sees it makes a program's running turn on the order of calls that only read, and lets no store through a reference be proven: a reference's type is the stamp, exactly, and a container is born with it |
| T961 | `Journal.pm`, no annotation: `my @entries; sub entries { return \@entries } sub note($what) { push @entries, $what; ... }`; main: `total(Journal::entries())` wanting `ArrayRef[Int]`, then `Journal::note("checked")` | `7`, `3` | 25b | The same: adoption would fault a file with no annotation at its own `push` |
| T962 | `my @seen; $seen[$_]++ for (3, 1, 3);`; a memo whose first store is index 2; a sieve, `$composite[$j] = true` from index 4; `$#buf = 7` | `4 0,1,0,2`; `6765`; the primes to 29; `8` | 25b | The arrays worth a type are filled out of order: a hole is not a fault |
| T963 | `class Point { } my Point @ps = ("not a point", 3); my Point %h = (a => 1);`, unerased; `package Int { } my Int @a = (1, "two");` | `ok not a point 3 1`; `ok 1 two` | 25b | `my CLASS @a` is Perl that perl runs, as `my CLASS $x` is (T945): a row of `DIFFERENCES.md` |
| T964 | `class A { method m returns Int { return 1 } } role R { method m returns Str { return "x" } } class B :isa(A) :does(R) { } my A $o = B->new; my Int $n = $o->m; say "n is $n";`; and a role's own `m` over its sub-role's, `$self->m` read in the sub-role | `n is x` (the roles perl); `xx` | 25c | An override is not only a method a class writes over one above it: a role's method goes over an inherited one, in a class with an empty block. The rule is of the class as composed, held to everything it is under |
| T965 | `field Int @xs :reader; ADJUST { $xs[2] = 7 }` and `for my $x ($o->xs)`; `field Int %h :reader`; a subclass's method or its own field's reader over the reader of a typed field | undef twice, then `7`; keys and values both; the subclass's value | 25c | "A reader of a typed field has the field's type" is true of a scalar's alone, and only while Q3's rule counts a reader as a method |
| T966 | `role Named { method name; method greet { ... $self->name ... } }`, the requirement met by a parent's method with no annotation, by a reader, by another role's method, in a class with an empty block | `hi ARRAY(0x...)`, `hi `, `hi HASH(0x...)` | 25c | A requirement with a type is met by things the class did not write: whatever meets it is held, where the class is composed |
| T967 | `class A { sub kind($class) returns Int { return 1 } sub show($class) { my $k = $class->kind; return "kind $k" } } class B :isa(A) { sub kind($class) returns Str { return "b" } } say B->show;`; `__CLASS__->kind` in a method, of a `B` | `kind b`; `inst b` | 25c | A class method called on a class method's first parameter or on `__CLASS__` is found as the program runs: only `NAME->m` names one sub |
| T968 | `sub g() { return ("u", "w") }` and `P->new(x => g(), n => "s", y => g())` with `field $n :param = 7`; `field $n :param //= 5; field $s :param \|\|= "dflt"` given `n => undef, s => 0`; `B::k($x, @rest)` over `A::k($x, $ys)`, pushing a string onto `$rest[0]`, called `$o->k(1, [2])` | `7`: `n` is never given; `5 dflt`; `2 s` | 25c | A pair of `new` is held only while every argument before it is one plain value; a `//=` field takes undef; and a `[ ... ]` stamped for the declared parameter is wrong for an override that takes it otherwise, so parameters' types are held in overrides, exactly |
| T969 | No annotation: `class Shape { method area { return 1 } } class Square :isa(Shape) { method side { return 3 } } my $debug = 0; say Shape->new->side if $debug; say "ran";` | `ran` | 25c | A receiver's type that nobody wrote, `Class->new`'s or `$self`'s, refuses no method: a program with no annotation compiles as it did |
| T970 | `my $m = 3; if (defined $m && !defined($m = undef)) { say defined($m) ? "still" : "gone"; }`; the same write in a `while`'s test, in an `elsif`'s test read in the `else`, in a guard's own test | `gone`, each | 25d | A test is not in the region it opens: a test with a write of the variable narrows nothing, and an `elsif`'s test is part of every arm after it |
| T971 | `sub show($p, $q) { return defined($q) ? "still" : "gone" } my $m = 3; say defined($m) ? show($m = undef, $m) : "undef";`; `defined($m) && show($m = undef, $m)` | `gone`, both | 25d | An arm of `?:` and the right side of `&&` have no "first statement that has a write": an expression is narrowed only if it has no write of the variable at all, and no order inside one is reasoned about |
| T972 | `if (defined $m) { $m = keep($m = undef, $m); }`, `keep` printing what its second argument is; `my @r = map { my $was = defined($m) ? "still" : "gone"; $m = undef; $was } (1, 2);` | `gone`; `still gone` | 25d | "The write is the statement's last act" is no rule: the statement that has a write is narrowed only when it is `$v = E;` or `$v OP= E;` and `E` has no write of `$v` |
| T973 | `my $m = 3; sub f($p = ($m = undef)) { return 1; } if (defined $m) { f(); say defined($m) ? "still" : "gone"; }`; the write in a method, an `ADJUST`, a field's initialiser, run by a call in the block | `gone`, each | 25d | A sub's write of a variable is not only in a sub's body: a variable is narrowed only if every write of it is in the statements of the function that declares it |
| T974 | `if ($c) { say "c"; } elsif (!defined $m) { return "left"; }` and then a read; `if (!defined $m) { say "undef"; return "left" if $quiet; }` and then a read | `c`, `gone`; `undef`, `gone` | 25d | A guard is one of a few shapes exactly: the `if` has no `elsif` and no `else`, and its block's last statement leaves with no modifier |
| T975 | `sub f() { return undef; } my $m; $m //= f(); say defined($m) ? "still" : "gone";`; `$m //= 5 if $c;` with `$c` false; `do { say defined($m) ? "still" : "gone"; $m = undef; } while (defined $m);` | `gone`, each | 25d | `$v //= E` narrows only when `E`'s type is under `T`, an `Any` being perhaps undef, and only as a statement with no modifier; and a `do { } while` runs its block before its test |

## Found proposing, reviewing and building steps 21c and 22d

Run 2026-12-04 under perl 5.42.0, as root on Linux with glibc; each
line of perl's is pasted from the run. T986 to T990 are the review's
(`briefs/step21c-22d-review/`, with its probes). Each is a golden test
of t/7100 to t/7294 but T986, which no test can see (a test's stdout is
a pipe), and T990, which is not mended.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T976 | Files `a` (5 bytes) and `1` (2 bytes); `my $n = "a"; say -s($n) + 1; say -f -e $n;` | `Argument "a" isn't numeric in addition (+)`, then `2`: the size of the file `1`; then `1`: two tests of the one file | 21c | A file test's brackets do not end its operand: refused when anything that would join it follows. A stacked test is refused (D400) |
| T977 | `$! = 77; mkdir("d"); say $!+0; say -d "d"; say $!+0; rename("d","e"); opendir(my $h,"e"); my @n = readdir($h); closedir($h); rmdir("e"); say $!+0; unlink("nope"); say $!+0;` | `77`, `1`, `77`, `77`, `2` | 21c | A call that works leaves errno as it was, a `readdir` to the end among them; only a failure sets it (D405) |
| T978 | An empty file `e`: `my $v = -s "e"; say "[$v]"; say "[", -z "e", "]"; say defined(-s "nope") ? "d" : "undef";` | `[0]`, `[1]`, `undef` | 21c | `-s` of an empty file is the integer 0, not the empty string the other tests say no with: written wrong from memory in the proposal's first text (D401) |
| T979 | `mkdir("d"); say unlink("d"); say $!+0, " $!"; say -d "d" ? "still" : "gone";` | `0`, `21 Is a directory`, `still`, and as root | 21c | perl asks before it unlinks and says EISDIR itself; the system's `unlink` says EPERM on a Mac. The runtime asks first (D403) |
| T980 | `open(my $o, ">", "a"); print $o "hello"; say -s "a"; say -z "a" ? "empty" : "not"; close($o); say -s "a";` | `0`, `empty`, `5` | 21c | What is printed is in perl's buffer, of perl's size. `-s` and `-z` of a file the program has open for writing are a fault (D402) |
| T981 | `say scalar gmtime(-1.9); say scalar gmtime(-0.5); say scalar gmtime(1.9);` | `Wed Dec 31 23:59:58 1969`, `Wed Dec 31 23:59:59 1969`, `Thu Jan  1 00:00:01 1970` | 22d | A date's argument is cut down, not toward zero as `int` cuts (D407) |
| T982 | A directory `z` holding `0` and `1`: `opendir(my $d, "z"); my $n = 0; while (my $f = readdir($d)) { $n++ } say $n;` | `4` | 21c | A `readdir` assigned in a `while`'s test is tested with `defined`, as a readline is: the loop does not end at the file called `0` (D404, D212) |
| T983 | `z` holding `0`: `my $f; while ($f = scalar(readdir($d))) { } say defined($f) ? "stopped at $f" : "the end";` | `stopped at 0` | 21c | But not under `scalar`, which perl tests for truth: the parser's mark of a builtin under `scalar` is read by the loop's rule too |
| T984 | `open(my $f, ">", "a"); opendir($f, ".");`; `opendir(my $d, "."); open($d, ">", "a");`; `open(my $f, "<", "/dev/null"); my $n = readdir($f);` | `Cannot open $f as a dirhandle: it is already open as a filehandle`, exit 25; `Cannot open $d as a filehandle: it is already open as a dirhandle`, exit 255; `readdir() attempted on handle $f opened with open()` and undef | 21c | perl's handle has room for a file and a directory and dies of the second. One handle is one or the other: faults (D404) |
| T985 | `say scalar gmtime(1e30);`, of `9223372036854775807`, of `1e17`, of `-1e17`; of `-62167219201`; of `253402300800` | `gmtime(1000000000000000019884624838656) too large`, `gmtime(...) failed` and undef, for the first four; `Fri Dec 31 23:59:59 -1`; `Sat Jan  1 00:00:00 10000` | 22d | perl's dates run past any year a program prints, to a string of no fixed width, and then to undef with two warnings. The years 0 to 9999, a fault outside (D407) |
| T986 | Run as `prog > out`: `print "x" x 5000, "\n"; my $n = -s "out"; say "size ", $n; say "empty" if -z "out";` | The file ends `size 0`, `empty` | 21c | Stdout sent to a file is a file open for writing too, and perl's buffer is 8192 where C's is 4096: `-s` and `-z` of the file stdout is are a fault (D402). No golden test sees it |
| T987 | `my $name = "nope\n"; if (-e $name) { say "yes" } else { say "no" }` | `Unsuccessful stat on filename containing newline`, then `no` | 21c | The line read and not chomped: perl warns, so a fault (D401, D277). Only when the test fails, and only of a newline that is last |
| T988 | `my @t = localtime(0); say "hour $t[2]"; die "stop\n";` under `TZ=EST5EDT,M3.2.0,M11.1.0`, and under `TZ=UTC` | `hour 19`, `stop`, exit 2; `hour 0`, `stop`, exit 255 | 22d | glibc looks for a file named for the rule before it reads it as one, and leaves ENOENT in errno, which is perl's exit. The runtime's first `localtime` keeps what the library left (D408) |
| T989 | `say floor(1e15); say floor(1000000000000000); say floor(999999999999999.5); say ceil(-0.5);` | `1e+15`, `1e+15`, `999999999999999`, `0` | 22d | perl's `floor` gives a float always, an integer's too, where `abs` and `int` give an integer. An Int only below 10^15 (D410); the proposal had 2^53 |
| T990 | `sub w { open(my $fh, ">", "cyc.txt") or die; my $h = { fh => $fh }; $h->{self} = $h; print {$fh} "hello"; return; } w(); my $n = -s "cyc.txt"; say "size $n"; open(my $in, "<", "cyc.txt"); my $l = <$in>; say defined($l) ? "read [$l]" : "read nothing";` | `size 0`, `read nothing` | 21b, 21c | **Not mended: the compiled program says `size 5` and `read [hello]`.** perl never frees a cycle, so its handle is never closed; a collection closes it. D276 and D402 rest on "perl closed it when it was dropped", which is false of a cycle (D406) |
| T991 | Any test that prints `readdir` of `.` | perl's list has `t` in it, the program's has not | 21c | The oracle runs perl where the test's source is at `t/NAME.pl`; the program's directory is empty (D282). A test filters `t` out and makes none (D406) |
| T992 | `$_ = "f"` (5 bytes): `say -s . "x"; say -s // 2; say scalar(gmtime + 1);` | `5x`, `5`, and `Use of "gmtime" without parentheses is ambiguous`, `Thu Jan  1 00:00:01 1970` | 21c, 22d | What follows a word with no operand is read by a table of perl's own for each word: `$_` or now only where the expression ends, refused before an operator (D400, D407) |

## Found proposing step 21d

Run 2026-12-05 under perl 5.42.0; the programs are in
`briefs/step21d/probes/`, each with `mk`, which opens its name for
writing, prints `hello` to it and gives the handle back. The last
column is the proposal's; nothing here is built. T997 to T1000 are
the review's (`briefs/step21d/review/`), run again by the proposer:
they end the exact mend, and T998 to T1000 are WRONG in the tree as
it is.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T993 | In a sub, then `-s "f"` after it returns: `my @a = (mk("f")); push @a, \@a;`; `my $x = { fh => mk("f") }; my $y = { other => $x }; $x->{other} = $y;`; `my $leaf = { fh => mk("f") }; my $c = { leaf => $leaf }; $c->{self} = $c;`; `my $fh = mk("f"); my $f; $f = sub () { my $g = $f; return $fh; };`; `my $o = { }; $o->{cb} = sub () { return $o; }; $o->{fh} = $fh;`; an object whose field is itself; a child object that holds its parent | `size 0`, each: eleven shapes in all, and the build as it stands says `size 5` for every one | 21d | T990 is not one program. Whatever a cycle reaches, perl never frees: the handle stays open until the program ends |
| T994 | Under `ulimit -n 256`: `for my $i (1 .. 400) { my $h = { }; $h->{self} = $h; if (opendir(my $dh, ".")) { $h->{dh} = $dh; $n++; } } say $n;`, and the same with `open(my $fh, "<", "/dev/null")` | `253`, both | 21d | A handle for reading and a directory's are held as one for writing is: perl runs out of them, and a collection that closes them opens 400 |
| T995 | `w()` as T990, then `open(my $g, ">", "f") or die; print $g "AB"; close($g); die "stop\n";`, and the file read after | `stop`, exit 25, and the file is `hello`: what the first handle held back is written over the second's as perl exits | 21d | The second `open` is of a file perl still has open for writing: D276's fault, once the handle is known to be held |
| T996 | Without a cycle, in a sub: `my $c = { }; $c->{self} = $c; my $top = { fh => mk("f"), c => $c };`; `my $h = { fh => mk("f") }; $h->{self} = $h; delete $h->{self};`; `my $o = { }; $o->{cb} = sub () { return $o; };` beside `my $fh = mk("f")`; `try { die { fh => mk("f") } } catch ($e) { }` | `size 5`, each | 21d | What points *at* a cycle is freed, a cycle broken is no cycle, a closure holds only what it mentions, and a `die`'s value goes with its `catch`: the mend must fault none of these |
| T997 | `sub tie_to($leaf) { my $c = { leaf => $leaf }; $c->{self} = $c; return 1; } my $leaf = { fh => mk("f") }; tie_to($leaf); for my $i (1 .. 4) { my $big = "x" x 1000000; } $leaf = undef; my $n = -s "f"; say "size $n";` | `size 0`. The exact mend's prototype: `size 5`; without the loop, the fault | 21d | Found by the review. A dead cycle that an earlier collection swept still holds what it pointed at, to perl: counting among what one collection finds unreached is not perl's count. The exact mend is not exact |
| T998 | `if (open(my $fh, ">", "f")) { print $fh "hello"; } my $n = -s "f"; say "size $n";` at the file's level; the same inside a sub, the `-s` after the sub returns | `size 0`; `size 5`. The build as it stands: `size 5`, both | 21b, 21c, 21d | Found by the review. **No cycle.** A `my` in an `if`'s test lives until the block round the `if` ends, to perl; the runtime's slot is dead when the `if` is |
| T999 | `sub ig($x) { return 1; } if (ig(mk("f"))) { my $n = -s "f"; say "size $n"; }` | `size 0`. The build: `size 5` | 21b, 21c, 21d | Found by the review. No cycle. What a test made is perl's until the statement ends, and an `if`'s statement ends after its block |
| T1000 | `sub w() { try { die mk("f"); } catch ($e) { $e = undef; my $n = -s "f"; say "size $n"; } return 1; } w();` | `size 0`. The build: `size 5` | 21b, 21c, 21d | Found by the review. No cycle. perl holds a `die`'s value for the whole `catch`, whatever becomes of the variable |
| T1001 | `sub logit($i) { open(my $fh, ">>", "log.txt") or die "no\n"; print $fh "$i\n"; return; } for my $i (1 .. 3) { logit($i); } say "done";`, and the file after; the same with `held(1)` first, which opens the log, prints and puts the handle in a hash that holds itself | `done`, and the file is `1`, `2`, `3`; with `held`: `2`, `3`, `1` | 21d | Found building it. What the loud mend costs: perl runs the first right, and the two cannot be told apart as they run. Stevan kept the fault for both (D413): the second `open` of the log faults, and `close($fh)` is the way |

## Found by the reviews of steps 22e and 26

Run 2026-12-07 under perl 5.42.0. The programs are in
`briefs/step22e-review/` and `briefs/step26-review/`, each rerun by the
proposer. Neither is a WRONG. Under the text as it was, T1002 dies by a
signal where it faulted, which is none of D13's three ways to stop; T1003
runs on where it faulted today, as perl does. (T1001 is step 21d's, on
its branch.)

| | The program | perl 5.42, of the erasure | Step | What it constrains |
|---|---|---|---|---|
| T1002 | `no warnings 'recursion'; sub walk($n, $acc) { ... 32 numeric operations ...; return $n >= 20000 ? $acc : walk($n + 1, ($acc + $c) % 1000); } say walk(0, 0);` (`briefs/step22e-review/stack/natural.pl`, bounded) | `24`. Today, under gcc and under clang: `fault: recursion too deep` (D68). With the operators' Int branch in place, under clang: SIGSEGV, exit 139, no message. Today, without it, under clang, a sub of 52 statements that recurses to the limit dies the same way (45 hold) | 22e, and D68 as built | Found by the review. At `-O0` a C frame grows with the operations in the function, and clang's by more: D68's count of 16 bytes a slot and 1 KB a call does not bound it. What `rt_enter` is told must cover the frame the C compiler makes, under both compilers, before anything makes the frame larger |
| T1003 | `sub split_ab($s) returns Bool { return $s =~ /(a)(b)/ } my @r = split_ab("ab"); say scalar(@r), ": @r";`; `sub has_x($s) returns Bool { return $s =~ /x/ } my @flags = map { has_x($_) } ("x", "y", "x"); say scalar(@flags);` | `2: a b`; `2`. Today: `fault: type: split_ab returns Bool, one value, and gave back 2`; `fault: type: has_x returns Bool, and gave back nothing` | 26 | Found by the review. A `returns` test also holds the count where a list is wanted, and there a match's value is not its type in a scalar (`/g` gives strings). A test proven by the types of its ways out is proven where a scalar or nothing is wanted, and made as now where a list is |

## Found by the review of step 8b

Run 2026-12-07 under perl 5.42.0, gcc 13 and clang 18 on x86-64, each
program under `ulimit -s 8176`; `briefs/step8b-review/`, with the
programs. Nothing of step 8b is built.

| | Program | perl prints | Step | Way out |
|---|---|---|---|---|
| T1004 | `sub f($n) { my $x = $n;` then 250 lines of `$x = $x % 1000 + K;` then `return $n >= 350 ? $x % 2 : 1 + f($n + 1); } say f(0);`, and the same to 450 | `351`; `451`. Built with gcc: the same, to 2,400 and on. Built with clang, today: `351`, and for 450 nothing, exit 139 | 8b | Under clang at `-O0` the sub's frame is about 20 KB, against 1,120 bytes counted: a bounded recursion of 450 runs off the stack, far inside the limit. And a measure of the stack against the count's 4 MB (the proposal's) faults the one to 350, which runs today: what stops a program about to run off the stack is to be measured against the stack that is there, or the stack made large enough that the count is reached first |
| T1005 | `t/944`'s program, `sub depth($n) { return $n == 0 ? 0 : 1 + depth($n - 1); } say depth(3742); say depth(3743);`, built as `make sanitize` builds it, with the proposal's measure | `3742`, `3743` (perl has no limit; the test's expected output is `3742` and D68's fault) | 8b | ASan's red zones make even this sub's frame larger than its count, so the measure runs out before `depth(3742)` returns and the test fails. "The count reaches them first" is not true under every build the suite is run with |

## The checks themselves

- A `fault` test that perl can't compile passes a check that only
  compares stdout, whenever nothing was printed first. Hence `perl -c`
  in D10.
- The natural test of "resizing a frozen array faults" never ends
  under perl: `for my $x (@a) { push @a, $x }`. Hence the time limit
  in D10, and such a test is written so that perl finishes.
- Two hash seeds agree on a two-key hash 48% of the time and on a
  three-key hash 25%. Hence eight seeds and the reading rule in D10.
  (Under 5.42, over the 435 pairs of seeds 1 to 30: 211 for the keys
  `a` and `b`, and 100 for `a`, `b` and `c`, which is 23%.)
- **`PERL_HASH_SEED=1` to `8` are nearly one seed.** The value is hex
  for the front of a 256-bit seed, the rest zero
  (`PERL_HASH_SEED_DEBUG=1` shows `0x1000...`), and
  `Hash::Util::hash_value("pine")` is 1813974225 under every one of
  them: only the order of walking the buckets moves. `my %h = (pine
  => 1, yew => 2, nut => 3); my @k = sort { 0 } keys %h;` puts `yew`
  second under none of the seeds 1 to 300, and in 9 of 40 runs
  without a seed. The check's seeds are 64 hex digits each.
- **A sort with a tie shows the hash's order**, and reading can't see
  a tie: `sort { $count{$b} <=> $count{$a} } keys %count` with two
  words at 7. Under eight real seeds two tied keys agree by luck about
  once in 128. Tests break their ties; steps 10 and 12 write tests
  that sort, so they are where this bites first, and a ninth seed is
  cheap if one in 128 turns out to be too many (D10 says eight).
- **The reading rule was mended at step 12a**, before any test of a
  hash was written, for what step 12's review found: it let an
  order through a `sort` whose block compares nothing or logs, a
  `map` or `grep` that prints between a `sort` and its `keys`, and
  `(keys %h)[0]`; and it rejected what shows no order (a hash
  counted, tested, copied, declared in a `my (...)`, handed to a
  parameter). Each has a fixture in `t/checks/`. It is still by
  pattern and errs toward rejecting: a list of `keys` that is only
  counted later (`my @k = (keys %h, 1); say scalar(@k);`) is
  rejected, and such a line goes in a `new` test or sorts.
- A program more than 100 calls deep makes perl warn, so it can't be
  a `same` test as D10 stands. Step 8.
- Plain `perl FILE` prints `é` as the single byte E9, in silence;
  with `-CSDA`, or with `use open ':std', ':encoding(UTF-8)';` in the
  file, it prints the two bytes of UTF-8. The oracle ran perl with
  `-CSDA` until step 3 (D24), so "the same file, given to perl" was
  true only with a flag the file didn't carry. Closed by D39: the
  oracle runs perl plain, and `t/checks/same-latin1-no-open` and
  `same-wide-no-open` go red if the flag comes back.
- `perl -c` says `FILE syntax OK` on stderr when all is well, so
  "nothing on stderr" for a compile means nothing but that line.
- 5.38 and 5.42 differ here, and nowhere else that these documents
  speak of (step 0 ran all of it under both): the apostrophe as a
  package separator (T71); `source::encoding`, which makes a non-ASCII
  source without `use utf8` an error, by the line (T73); the builtins
  `use v5.42` imports (`true`, `false`, `trim`, `ceil` and nine more);
  `for my ($k, $v)`, experimental until 5.40; `try`, stable from 5.40;
  `:reader`, `__CLASS__`, `:writer`, `my method` and `->&`, each newer
  than 5.38; `^^`, `^^=`, `any`, `all`.
- **What a review got past the oracle check, and which step closes
  it.** A reader was given `t/checks.py` and perl and asked to get a
  wrong test through. What was cheap is closed (the seeds; `scalar`,
  `sort` and a string that runs code in the reading rule; headers
  that `t/run.sh` and the check read differently; `PERL_HASH_SEED` or
  `PERL5OPT` in a test's `# env:`; a `.stdout` beside a real test)
  and each has a fixture in `t/checks/`. What is left:
  - A `dies` test in which perl also warns, or which ends with `exit
    255` and no `die`, is accepted: perl's stderr is the `.expected`,
    whatever is in it. Step 15, with `die` and `warn`. **Closed at
    step 15** (D149): perl is run once more with every warning that is
    not the program's own `warn` marked (`t/oracle/Warned.pm`, which
    overrides `warn` to tell the two apart), and `t/checks/dies-perl-warns`
    goes red if the mark is not looked for. One that exits 255 without
    a `die` would need `exit`, which is step 21's. **Closed at step 21a** (D220):
    `Warned.pm` marks `exit`, and `t/checks/dies-exits` goes red if the
    mark is not looked for.
  - A test that writes a file leaves it for the next of perl's nine
    runs (one to compile, eight seeds), so the check fails it the
    first time, blaming the seed, and passes it ever after. Step 21:
    each run gets a clean place to write.
  - perl is given an environment of `PATH` and the seed, and a pipe
    for stdin; the compiled program gets the whole environment and a
    file. `%ENV`, `-t`, `localtime` and `time` show the difference.
    Steps 21 and 22: one environment for both, and `TZ` pinned.
    **Closed at step 21a for the environment** (D220): perl and the
    program are given `PATH`, the knobs and the test's `# env:`, perl
    its seed beside them; `t/checks/same-env-machine` and
    `same-env-knob` go red if either sees more. stdin is a pipe for
    perl and a file for the program still (`-t` is not in the
    language); `TZ` is step 22's.
  - `-CSDA` is not `perl FILE` for a character past ASCII: closed at
    step 3 (D39).
  - A `new` test is not checked at all. The first two are step 12a's,
    for D27's order: 1503, from the model (a Python dict keeps the
    order of first storing), and 1542, by hand. perl agrees with 1503
    line for line once each line's values are sorted, which was looked
    at once and is checked by nothing. Step 27 brings the next, and
    should bring a check.
  - The reading rule pairs quotes by counting them, so an apostrophe
    in a heredoc, a `q{"}`, a `tr/'//` or a `#` in a pattern hides
    what follows; and it doesn't know `% h` with a space, `%::h`, or a
    dumper. Steps 16 and 19 bring those constructs and teach the
    reader each one; until a step does, the compiler refuses them.
  - `no warnings`, `$SIG{__WARN__}` and closing STDERR keep a warning
    off stderr. None is in the language (D16), so the compiler is the
    net: a test must compile. The same goes for `BEGIN { exit }`,
    which makes `perl -c` say nothing about the rest of a file.
- A program's own `sub trim` or `sub ceil` is still the one called
  under `use v5.42`, not the builtin, and perl says so twice as it
  compiles (`Prototype mismatch: sub trim ($) vs none`, `Subroutine
  trim redefined`). So it is refused on both counts (D21, D15).
