# Step 25's proposal, attacked for soundness (2026-12-03)

The invariant: a place declared `T` never holds a tag outside `T` unless
the program was refused or faulted first. Every recommended option (a)
is assumed, and only 25a. Each finding has a directory here with
`annotated.pl` (as the proposal would have it written) and `erased.pl`
(each annotation blanked, same columns). Every output below is pasted
from a run of the erasure, perl 5.42.0 and the compiler as it is today
(`node bin/curlyc.ts -o OUT erased.pl`), stdin `/dev/null`.

Ranks: HOLE, accepted by the text with no test and a wrong tag in a
typed place; GAP, the text does not decide and the obvious
implementation is a hole; NOTE.

| # | Rank | Finding | Typed place, tag it ends up with |
|---|---|---|---|
| 1 | HOLE | A typed `my` is read before its initialiser has run, by a named sub (subs are hoisted; a file's `my` is in scope of every sub below it) | `Int $first`, and `peek`'s `returns Int`: UNDEF |
| 2 | HOLE | `int` is not `Int`: `rt_num_int` returns a Num at 2^64 and beyond and at -2^63 and below. The proposal's own cure for `/` is `int(10 / 2)` | `Int $n`: NUM |
| 3 | HOLE | `length` of undef is undef here as in perl (`rt_length`, first line); the proposal says it is `Maybe[Int]` "there" | `Int $u`: UNDEF |
| 4 | HOLE | Builtins that write their argument are no "assignment": `chop`, four-argument `substr`, `open`'s target, `++`/`--` on a `Bool` | `Num $x`: STR; `Int $n`: STR; `Bool $t`: INT; `Maybe[Int] $fh`: GLOB |
| 5 | GAP | Compound assignment is not named. `/=`, `**=`, `.=`, `x=`, `-=` with a Num, `\|\|=`, `//=`, `+=` on a Bool each change the tag | `Int`: NUM or STR; `Maybe[Int]`: NUM; `Bool`: INT |
| 6 | GAP | A list assignment with fewer values than targets stores undef in the rest; no value "reaches" them | `Int $q`, `$y`, `$x`: UNDEF |
| 7 | GAP | `returns T` and a sub that gives no value or gives one without `return`: `return;`, an empty body, a last statement that is a `my` or an assignment, a list-shaped `return` in a list call | `Int $a1`, `$a2`: UNDEF; `$a3`: STR; `$a4`: NUM |
| 8 | GAP | Where a parameter and a `:param` field are tested is not said. At the call site by position is a hole three ways: a call through `\&f`, a list in the arguments that shifts positions, `Class->new(@args)`, and every method call (25c) | `Int $n` parameter: STR, NUM; `field Int $n`: STR |
| 9 | GAP | Rows where the guess is wrong in today's runtime: `**`, `&&`/`\|\|`, `srand`, `open`, unary `+`, `<FH>` | see below |
| 10 | NOTE | Things tried that hold, and three refusals that will hurt | |

## 1. HOLE: read before the initialiser

Q5 (a) asks that a typed scalar *has* an initialiser, not that it has
run. `01-read-before-initialiser/annotated.pl`:

    use v5.42;
    my Int $first = peek();
    my Int $n = 5;
    sub peek() returns Int { return $n; }
    say defined($first) ? "first is defined" : "first is undef";
    say defined(peek()) ? "now defined" : "now undef";

Every flow is `Int` into `Int` (Q4: accepted, no test). perl and the
compiler, on the erasure, both:

    first is undef
    now defined

`$first`, an `Int`, holds UNDEF, and so did `peek`'s return. Step 26
with `$n` in an `int64_t` prints `first is defined`. The second
program, `b-annotated.pl`, needs no second variable: `my Int $x =
seen(); sub seen() returns Int { return defined($x) ? 1 : 0; } say $x;
say seen();` prints `0` then `1` in both. The same shape is open to a
class's method below a file's `my`. (Fields hold: perl 5.42 and the
compiler both run every field's initialiser before any `ADJUST`, a
parent's included, and `$self` is not in scope in an initialiser.)

## 2. HOLE: `int`

`02-int-is-not-Int/annotated.pl`:

    use v5.42;
    my Num $big = 1e20;
    my Int $n = int($big);
    say $n;
    my Int $m = int(-9223372036854775808.0);
    say $m;
    my Int $ok = int(10 / 2);
    say $ok;

perl and the compiler both:

    1e+20
    -9.22337203685478e+18
    5

`runtime/num.c`, `rt_num_int`: `if (d > -TWO_63 && d < TWO_63) return
rt_int(...); return rt_num(d);`. The result's tag follows the value, so
the only sound row is `Num`, and then the proposal's `my Int $n =
int(10 / 2)` is refused. The ways out are a test where `int`'s result
enters an `Int` (Q4 (b) for this one builtin) or a fault in `int`
beyond 2^63, which changes a program with no annotation (rule 3).
`abs` is the same: `abs(-1e19)` prints `1e+19` in both, `abs(-1e15)` an
Int.

## 3. HOLE: `length`

`03-length-of-undef/annotated.pl`:

    use v5.42;
    my %h = (k => "abc");
    my Int $n = length($h{k});
    my Int $u = length($h{zz});
    say $n;
    say defined($u) ? "u is defined" : "u is undef";

perl and the compiler both:

    3
    u is undef

`runtime/rt.c`, `rt_length`: `if (a.tag == RT_TAG_UNDEF) return a;`.
The row is `Int` only when the argument's own type is not `Any` and not
a `Maybe`: one result column cannot say it.

## 4. HOLE: builtins that write their argument

Q4's places are "a `my`, an assignment, a parameter, a `returns`, a
field". `04-changers/annotated.pl`:

    use v5.42;
    my Num $x = 0.05;
    chop($x);
    say $x ? "x is true: the string 0.0" : "x is false: a number";
    my Int $n = 512;
    substr($n, 0, 1, "x");
    say $n;
    my Bool $t = true;
    $t++;
    say $t;
    my Maybe[Int] $fh = undef;
    open($fh, '<', '/etc/hostname') or die "no /etc/hostname";
    say ref($fh);
    close($fh);

perl and the compiler both:

    x is true: the string 0.0
    x12
    2
    GLOB

`Num $x` holds STR (`rt_chop` always returns `rt_string`; the truth of
`"0.0"` shows it, and step 26 with a double there prints the other
line), `Int $n` holds STR, `Bool $t` holds INT 2, `Maybe[Int] $fh` a
GLOB. Held: `chomp` leaves a number's tag (`rt_chomp`); `++` and `--`
keep an `Int` an Int or fault `integer overflow`; `++` on a Num gives
an Int or a Num; on undef the Int 1; on a string that is no number it
faults (`"az"++` is not in the language).

## 5. GAP: compound assignment

`05-compound-assignment/annotated.pl`:

    use v5.42;
    my Int $q = 1000000000000000;
    $q /= 1;
    my Int $back = $q + 0;
    say $back;
    my Int $p = 2;
    $p **= 2;
    say $p;
    my Int $s = 5;
    $s .= "a";
    say $s;
    my Int $r = 5;
    $r x= 2;
    say $r;
    my Int $h = 7;
    $h -= 1.5;
    say $h;
    my Int $o = 0;
    $o ||= "str";
    say $o;
    my Maybe[Int] $d = undef;
    $d //= 2.5;
    say $d;
    my Bool $f = false;
    $f += 0;
    say "[$f]";
    say $q;

perl:

    1000000000000000
    4
    5a
    55
    5.5
    str
    2.5
    [0]
    1000000000000000

The compiler prints the first eight lines the same, then:

    fault: a whole float this size prints two ways in perl (add 0 to print the integer) at .../05-compound-assignment/erased.pl line 27.

That last fault is D36's, and is the proof that `Int $q` holds a Num
after `/= 1`. If `$v OP= e` is checked as `$v = $v OP e`, each of these
is refused; the text has to say so, and `||=`, `&&=` and `//=` need
Q5's rule and the join spelled out.

## 6. GAP: a list assignment that runs short

`06-list-assignment-short/annotated.pl` (Q1 has `my (Int $a, Str $b) =
...`):

    use v5.42;
    my (Int $p, Int $q) = (1);
    say defined($q) ? "q is defined" : "q is undef";
    my Int $x = 1;
    my Int $y = 2;
    ($x, $y) = (7);
    say defined($y) ? "y is defined" : "y is undef";
    ($x) = ();
    say defined($x) ? "x is defined" : "x is undef";

perl and the compiler both:

    q is undef
    y is undef
    x is undef

No value of any type reaches `$q`. With a list whose length is not
known (`= @a`, `= f()`) the test has to be on each target after the
assignment, absent values included. `for my Int $i (...)` is in Q1 and
not in Q4's list of places either; the loop itself holds (the variable
is read-only, a store to the array inside the loop faults, and a store
to a variable the list names is refused).

## 7. GAP: `returns T` with no value, or with one no `return` gives

`07-returns-without-a-value/annotated.pl`:

    use v5.42;
    sub nothing() returns Int { return; }
    sub empty() returns Int { }
    sub last_is_a_my() returns Int { my $s = "str"; }
    sub pair() returns Int { return (1.5, 2); }
    my Int $a1 = nothing();
    my Int $a2 = empty();
    my Int $a3 = last_is_a_my();
    my (Int $a4) = pair();
    say defined($a1) ? "a1 defined" : "a1 undef";
    say defined($a2) ? "a2 defined" : "a2 undef";
    say $a3;
    say $a4;

perl and the compiler both:

    a1 undef
    a2 undef
    str
    1.5

D18 faults only for a list-shaped `return` in a scalar call and for a
sub ending in `if`, a loop, a block or `try`. `return;` and an empty
body give undef in silence (D79); a last statement that is an
expression is the value (`push`, `$h{x} = ...`, `$x++`, and `say`,
which gives 1 though it "has no value" as an expression); and
`return (1.5, 2)` is legal in a list call, where a checker that types a
comma list by its last item (`2`, an `Int`) lets 1.5 into `Int $a4`.

## 8. GAP: where the test of a parameter is

`08-where-a-parameter-is-tested/annotated.pl`:

    use v5.42;
    use experimental 'class';
    sub f(Int $n) returns Str { return "f got $n"; }
    my $g = \&f;
    say $g->("str");
    sub three(Int $n, Num $x, Num $z = 0) returns Str { return "n=$n x=$x z=$z"; }
    my @e = ();
    say three(@e, 2.5, 1.5);
    class Point {
        field Int $n :param;
        method n() returns Int { return $n; }
        method add(Int $k) returns Int { return $n + $k; }
    }
    my @args = (n => "7.5");
    my Point $p = Point->new(@args);
    say $p->n;
    say $p->add(0.25);

perl and the compiler both:

    f got str
    n=2.5 x=1.5 z=0
    7.5
    7.75

Q4 tests "where a value of type `Any` reaches" a place and trusts a
subtype; Q8 says "a sub's call is held to its signature's types". If
that is done at the call: `$g->("str")` has no call that knows `f`;
`three(@e, 2.5, 1.5)` matches `2.5` to `Num $x` and `1.5` to `Num $z`
by position and puts 2.5 in `Int $n`; `Point->new(@args)` has no
`n =>` to read; and `$p->add(0.25)` is a method call, which 25a does
not type. The test has to be in the callee, always, and a call may
skip it only when no argument is list-shaped and the sub is called by
name.

## 9. GAP: rows where the guess is wrong

`09-rows/annotated.pl`, each line a row as one would guess it:

    use v5.42;
    my Int $two = 2;
    my Int $fifty = 50;
    my Int $pw = $two ** $fifty;
    my Int $pw2 = $pw + 0;
    say $pw2;
    my Bool $flag = false;
    my Int $and = $flag && 5;
    say "[$and]";
    my Int $seed = srand(0);
    say $seed;
    my $fh;
    my Bool $opened = open($fh, '<', '/nonexistent/file');
    say defined($opened) ? "opened is defined" : "opened is undef";
    my Num $plus = +"1e15";
    say $plus;
    my Str $line = <STDIN>;
    say defined($line) ? "line is defined" : "line is undef";
    say $pw;

perl:

    1125899906842624
    []
    0 but true
    opened is undef
    1e15
    line is undef
    1125899906842624

The compiler prints the first six the same, then `fault: a whole float
this size prints two ways in perl (add 0 to print the integer) at
.../09-rows/erased.pl line 19.`

- `Int ** Int` follows the value (D35): `3 ** 2` an Int, `2 ** 2`,
  `2 ** 50`, `1 ** 1`, `3 ** 40`, `3 ** -1` Nums. The row is `Num`.
- `&&`, `||`, `//` give an operand, not a new value: `false && 5` is
  the Bool. The text gives a rule for `Maybe[T] // U` only where `U`
  is a `T`; the others need the join written down (`$m // 2.5` is 2.5).
- `srand` gives the Str `0 but true` for a seed of 0 (`seeded`,
  `runtime/num.c`).
- `open` gives the Int 1 or undef, never a Bool; `close` the Int 1;
  `warn` and `eof` a Bool.
- Unary `+` gives its operand untouched, a Str or a Bool as it was.
- A line read is undef at the end of the input.
- Also value-dependent: `/` (an Int past 2^53 divided exactly gives an
  Int), `abs`, unary `-` (an Int for an Int, else a Num). `refaddr`
  gives an Int or undef, `blessed` and `reftype` a Str or undef.

Held as one would guess: `+ - *` on two Ints, `%` whatever it is
given, the bit operators and shifts (an Int or a fault), `<=>`, `cmp`,
`index`, `rindex`, `ord`, `hex`, `oct`, `time`, `push`, `scalar(@a)`,
`$#a`, a hash's count: Int. `sqrt`, `rand`, `exp`, `log`, `sin`, `cos`:
always the Num tag. `. x join sprintf lc uc ucfirst substr`, a string
with one variable in it: always STR, a Bool operand included. Every
comparison, `!`, `not`, `xor`, `defined`, `exists`, `isa`, a match
where one value is wanted: BOOL. A range's items: Ints (a string as an
end faults). Literals: `1e3`, `1.0`, `1000000000000000.0` are Nums,
`0x10`, `0b11`, `1_000` Ints, and one past 2^63 - 1 is refused.

## 10. NOTES

Tried, and holds:

- Every way to alias a typed scalar from untyped code is already
  closed in the language, given Q6 (a): a loop's variable, `$_`, `$a`
  and `$b` are read-only and `\` of them is cut; `@_` is not in the
  language; `\(...)` and `&$f` are cut; a ternary or an assignment on
  the left of `=` is refused; `my` under a modifier, in a ternary's arm
  or right of `&&` is refused; `state`, `our`, `weaken`, `do { }` are
  not in. Q6's refusal has to cover a typed field and a typed
  parameter too: `method r() { return \$n; }` with `$n` a field, and
  `my $r = \$n` with `$n` a parameter, both compile today and both
  write through (`str` printed, perl and the compiler).
- `Class->new` is always that class's object: `sub new` in a class is
  refused (D178), and so is a sub with a class's name (T407).
  `$c->new` on a string is refused.
- Rule 2: found nothing. A fault is not caught by `try` (D13), and
  `my Point $p` does not compile today (`after 'my', expected a
  variable, found 'Point'`), so rule 3 loses no program either.
- `Int <: Num <: Str` with nothing converted is sound as tags. For
  step 26: a `Num` may hold the Int 9007199254740993, which no double
  holds.

To be said in the text:

- A `:repr` instance does not carry the OBJ tag: `class Stack
  :repr(ARRAY) { ... } my $s = Stack->new(1, 2); say ref($s), " ",
  reftype($s);` prints `Stack ARRAY`, and `rt_blessed` asks
  `v.tag == RT_TAG_OBJ || repr_instance(v)`. Q3's "one comparison"
  for a class's name faults on such an object, and a tag test for
  `ArrayRef` or `CodeRef` passes one.
- `$m // die "..."` compiles today; `$m // return ...` and `$m //
  next` do not (`return is a statement, not a value`).

Refusals that will hurt (not holes): `my Int $n = int($x / 2)` once
`int`'s row is right; `my Bool $ok = 1` and `return 1` from a `returns
Bool`; `while (my Str $line = <STDIN>)`, which must be `Maybe[Str]`
and is then no `Str` inside the loop without flow (Q5 (b)).
