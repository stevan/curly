# The adversarial review of step 25c's proposal (2026-12-04)

A reader who did not write the proposal (`PLAN.md`, "25c: method calls,
overrides, a sub's type"), given it, 25a and 25b as built, perl 5.42,
the roles perl and the compiler, asked for a place the text's rules
would call proven that can hold a value outside its type, a refusal or
a stamp that is wrong for the method that runs, and a program with no
annotation that would stop compiling.

Nothing of 25c is built. Every program here compiles today, where a
method call is an `Any` and tested where it lands: so **today's fault
at the typed place is the evidence**. It is the test Q1 (a) would call
proven, failing. Each program was run by `./run.sh FILE` (perl on the
erasure, the roles perl for a role; the compiler with
`CURLY_TYPE_CHECK_ALL=1`), and every output is in `OUTPUT.txt`, pasted
whole. A `-as-proposed.pl.txt` is the same program with the proposal's
own spelling, which no parser reads yet.

No finding is a hole in soundness as fact 1 has it: every method still
tests its own. Each "hole" is a test the text would call **proven**
that fails, which under the knob is `internal:` and, once step 26
takes the proven tests away, is WRONG.

| Finding | Kind | Directory | What the text must say |
|---|---|---|---|
| 1. A role's method is over an inherited one, a role's own over its sub-role's, and neither is "a method of a class that has the name of a method above it" | hole, in the wording | `f1-role-over-inherited/` | Q3 holds **every method a class ends with** to every method of its name the class would have had without it: the inherited one, each role's, each sub-role's; checked where the class is composed |
| 2. "A reader of a typed field has the field's type": an array's reader gives its holes, a hash's its keys; and a reader overrides and is overridden | hole, in the wording | `f2-readers-writers/` | A **scalar** field's reader; an array's or a hash's is a list with no type. Readers and writers are methods to Q3, on both sides |
| 3. A requirement is met by an inherited method, a reader, an array's reader, a writer, another role's method, a parent's role's: none is "a class's method that meets a role's requirement" | hole, in the wording | `f3-requirement-met-elsewhere/` | Q6's rule is on **whatever meets it**, checked at the class that does the role; and what the refusal tells a class whose parent, with no annotation, supplies the method |
| 4. `$class->kind` and `__CLASS__->kind` are found as the program runs; "a sub's call by name" is true of `Shape->kind` alone | hole, in the wording | `f4-class-methods/` | Those two are `Any`, or Q3 holds class methods too |
| 5. Q4: a list among `new`'s values moves every pair after it; `//=` and `\|\|=` fields take an undef or a false; "one for one" does not say what a slurpy, a method with no signature, `$` or one parameter more is | wording invites a wrong refusal and a wrong stamp | `f5-arguments-and-new/` | `new`'s pairs are held only while everything before is a pair of one plain value; a `//=` or `\|\|=` field as D373.4 has a parameter; "one for one" spelt out, and the price said of parameters too |
| 6. `Shape->new->side if $debug;`, with no annotation anywhere, compiles today | gap: rule 2 of D365 | `f6-no-annotation/` | Which receivers' types were "written": a declared variable's and a `returns`', and never `Class->new`'s, `__CLASS__->new`'s or a writer's |
| 7. Q1's list of receivers reads as closed and is not what the checker has: an element, a sub's call, `//`, `?:`, `shift` | gap | `f7-receivers/` | One sentence: any expression whose type is a class, a role or a `Maybe` of one; or the four forms and no other |
| 8. "All of it in `types.ts`" | note | `f8-not-only-types-ts/` | The parser, `compose.ts`, the generator, and the oracle's own regular expression, which does not see `returns Str;` |
| 9. The table: every row holds | note | `f9-table/` | Nothing |
| 10. The tree: no program of it is refused by Q3 (a) | note | `f10-tree-scan/` | Nothing; the count can be cited |
| 11. Q2's idioms, Q5, Q7, Q8 | notes, one argued | below | below |

## 1. A role's method over an inherited one (hole, in the wording)

Q3: "A method of a class that has the name of a method above it, or of
a role it does; and a class's method that meets a role's requirement".
Composition has four more ways to put one method over another
(`compose.ts`, D336), and in none of them is the method that wins
written in the class:

`a-role-over-inherited.pl`: `A::m returns Int`, `role R { method m
returns Str }`, `class B :isa(A) :does(R) { }`. Each `returns` is true
where it stands. `my A $o = B->new; my Int $n = $o->m;`

    --- perl, on the erasure:
    n is x
    --- the compiler:
    fault: type: $n is Int, and was given a Str at a-role-over-inherited.pl line 7.

Under Q1 (a) `$o->m` is "the type its method declares, found from the
receiver's type", `Int`, and proven: `B` has no method of its own for
Q3 to look at.

- `b-untyped-role.pl`: the same with no annotation in the role. Q3's
  refusal of "an override with no `returns`" has no line of the class
  to stand on, and the price is paid by **a role with no annotation**,
  which the text's price does not name.
- `c-role-param.pl`: Q4's half. `A::add(ArrayRef[Int] $xs)`,
  `R::add(ArrayRef[Num] $xs)`; through `my A $o` a `[1, 2]` would be
  stamped `Int` and reach `R`'s: perl `R:2`, a fault. (It is the
  table's third row, come by a role.)
- `d-own-over-both.pl`: `C :isa(A) :does(R)` with its own `m returns
  Str`, under `R`'s `Str` and not under `A`'s `Int`. The class's method
  must be held to both; a build that holds it to "the" overridden, the
  role's being nearest, passes it.
- `e-role-over-subrole.pl`: `role R { method m returns Int; method
  twice { my Int $x = $self->m; ... } }`, `role R2 :does(R) { method m
  returns Str }` (T820: a role's own is over its sub-role's). `$self`
  in `R` is "of the role it is written in", so `$self->m` is `Int`,
  proven; perl prints `xx`. No class is in it.
- `f-below-role.pl`: `C :isa(B)`, `B` having `m` from `R`: `C`'s `m`
  is over a method no class above it wrote.

**Amendment.** Q3 is a rule about a class as composed: for each name,
the method the class ends with is held to every method of that name it
would otherwise have had (the parent's as the parent ends with it,
each role's, each sub-role's under a role's own), and a role's own
method to its sub-roles'. The refusal for a role's method with no
`returns` over an inherited typed one says which of the three files to
change.

## 2. Readers and writers (hole, in the wording)

Q1: "A reader of a typed field has the field's type."

`a-array-reader.pl`: `field Int @xs :reader; ADJUST { $xs[2] = 7 }`,
`for my Int $x ($b1->xs)`. The field's type is `Int`; the reader gives
a list with two undefs in it (D375).

    --- perl, on the erasure:
    x is
    x is
    x is 7
    --- the compiler:
    fault: type: $x is Int, and was given undef at a-array-reader.pl line 5.

`a4-hash-reader-keys.pl`: `field Int %h :reader`: the reader gives the
keys too; perl `v is k`, `v is 1`; the compiler faults, `$v is Int,
and was given a Str`. (`a2`: where one value is wanted an array's
reader is a fault already, perl giving the count.) It is T958 again: a
read called "a `T`".

And Q3 says "method" throughout, where a reader is on either side of
an override, each of these valid Perl, each printing `k is x` under
perl and faulting today at `my Int $k = $o->n`:

- `b-field-again.pl`: `A { field Int $n :reader }`, `B :isa(A) { field
  Str $n :reader }`: a field of the same name is another field, and
  its reader overrides. Nothing in `B` is a method, and nothing lacks
  a `returns`.
- `c-method-over-reader.pl`: `B { method n { "x" } }` over `A`'s
  reader.
- `d-reader-over-method.pl`: `B { field $n :reader }` over `A::n
  returns Int`. The refusal "in words that say what to write" has no
  `returns` to ask for: it is the field's type.
- `f-role-reader-over-inherited.pl`: finding 1 with a reader.
- `e-writer.pl`, `g-writer-today.pl`: a writer is a method with one
  parameter of the field's type, tested today (`fault: type: $n is
  Int, and was given a Str`), and gives back the object. A method
  overrides one (`B::set_n($v)` over `A`'s writer, perl `not the
  object`) and one overrides a method. The proposal does not say the
  word: what a writer's call is (the receiver's type? the class it is
  written in?), whether Q4 refuses `$o->set_n("x")`, whether Q3 holds
  an override of one.

**Amendment.** "A reader of a typed scalar field has the field's type;
an array's or a hash's reader is a list, and has none. To Q3 a reader
is a method with no parameter that returns its field's type, and a
writer one that takes its field's type and returns the class it is
written in."

## 3. A requirement met by what the class did not write (hole, in the wording)

Q6: "by Q3's rule every class that does the role gives a `name` that
returns a `Str`", and Q3: "a class's method that meets a role's
requirement". The roles perl, and the compiler (T808, T823), take six
other things for it. Each program is `role Named { method name returns
Str; method greet returns Str { my Str $n = $self->name; ... } }`,
erased by hand:

| Met by | Program | perl | The compiler, today |
|---|---|---|---|
| a parent's method, the parent with no annotation | `a-inherited` | `hi ARRAY(0x...)` | `fault: type: $n is Str, and was given an ArrayRef` |
| a reader of an untyped field | `b-reader` | `hi ` | `fault: type: $n is Str, and was given undef` |
| an array's reader | `c-array-reader` | `hi 2` | `fault: P->name returned a list where one value is wanted` |
| a writer, `:writer(name)` | `d-writer` | dies `Too few arguments` | `fault: too few arguments for P->name` |
| another role's method | `e-other-role` | `hi HASH(0x...)` | `fault: type: $n is Str, and was given a HashRef` |
| a parent's role's method | `f-parent-role` | `hi 2.5` | `hi 2.5` |

In `a`, `e` and `f` the class that does the role has nothing in its
block. Also found: a role may require what its own sub-role gives, and
give what its sub-role requires (both compile, both print `p`); two
roles may require one name (`g-two-requirers`), so a class's method is
held to both types, and `returns Int` and `returns Bool` beside each
other can be met by nothing.

What the roles perl takes for a requirement, each run: `method name;`,
`method name ;`, `method name` and `;` on the next line, and `method
name :lvalue;` compile; `method name();` and `method name($x);` are
`syntax error ... near ");"`. `method name; method name;` and a
requirement beside a definition compile under the roles perl and are
refused by the compiler already (T826).

**Amendment.** "Whatever meets a requirement, as `compose.ts` finds it,
is held to the requirement's type where the class is composed: a
method of the class's, of a parent's, of another role's; a reader, by
its field's type; a writer and an array's or hash's reader never meet
a typed one." And the words of the refusal when the class has nothing
to change.

## 4. Class methods found as the program runs (hole, in the wording)

Q1: "A class method's call, `Shape->make(...)` (D323), is a sub's call
by name to this." True of a class's name. `LANGUAGE.md`, "Class
methods": `$class->kind` and `__CLASS__->kind` "reach the class the
parameter names, found as the program runs".

`a-class-param.pl`: `A { sub kind($class) returns Int; sub show($class)
{ my Int $k = $class->kind; ... } method inst { my Int $k =
__CLASS__->kind; ... } }`, `B :isa(A) { sub kind($class) returns Str }`.

    --- perl, on the erasure:
    kind 1
    kind b
    inst b
    --- the compiler:
    kind 1
    fault: type: $k is Int, and was given a Str at a-class-param.pl line 5.

Q3 says "a method of a class", and a class method is a `sub`. A build
that types every `classcall` by "the sub of that name in the class it
is written in" has `$k` proven. `b-by-name.pl`: by a class's name the
call is exact, `C->kind` reaching `B`'s, and the text is right.

`c-class-new.pl`, held: `$class->new(tag => [1, 2])` and
`__CLASS__->new(...)` in `A`, where two classes below each have a
`tag` of another type. A parameter's name is once in a chain, so a key
that is the written class's own is the same field in every class
below; one that is not is left alone. The text says `Class->new` only:
say whether the other two are in.

**Amendment.** "`$class->m` and `__CLASS__->m` are `Any`, as today"; or
Q3 holds a class method to the one above it.

## 5. Q4: arguments, `new`'s pairs, and "one for one" (wording invites a wrong refusal and a wrong stamp)

**(a) A list among `new`'s values.** "For `Class->new(key => VALUE,
...)` with each key written as a word or a string, each value is held
to the field whose `:param` it is." D373.4 has "each argument up to it
is one plain value"; this sentence does not. `a-new-shifted.pl`:

    class P { field $x :param; field $u :param = 0; field $w :param = 0; field $s :param = 0;
              field Int $n :param :reader = 7; field $y :param = 0; }
    sub g() { return ("u", "w") }
    my $p = P->new(x => g(), n => "s", y => g());
    say $p->n;

perl `7`, the compiler `7`: the pairs are `x => "u"`, `w => "n"`, `s
=> "y"`, `u => "w"`, and `n` was never given. As worded, `n => "s"` is
refused, "a `Str`", for a field it does not reach. (A `[ ... ]` cannot
be moved to another field this way, only into a key's place, where
perl dies too: the stamp is safe, the refusal is not.) `e-new-splat.pl`:
a hash or an array before the pairs runs today.

**(b) `//=` and `||=`.** `b-new-undef-default.pl`: `field Int $n
:param //= 5; field Str $s :param ||= "dflt";`, `P->new(n => undef, s
=> 0)`: perl `5 dflt`, the compiler `5 dflt`. "Each value is held to
the field" refuses `n => undef`. 25a knows it of a parameter
(`types.ts`: "an undef or a false given to a `//=` or `||=` parameter";
`c-sub-undef-default.pl`, `f(undef)` of `sub f(Int $x //= 5)` prints
`5`), and the text should carry it to fields and to methods.

**(c) "Its parameters' types are the overridden's, exactly, one for
one."** `d-unnamed.pl`, each override valid Perl, perl and the compiler
`BB1BB`:

    class A { method m(Int $x) ...  method k(Int $x, Int $y = 2) ...  method j(Int $x) ...  method i(Int $x) ... }
    class B :isa(A) { method m($) ...  method k(Int $x, @rest) ...  method j { ... }  method i(Int $x, Str $more = "x") ... }

The text does not say which are refused: a parameter with no name
(which cannot carry a type: `the type Int before a parameter with no
name: a type is of a variable`), a slurpy over typed scalars, a method
with no signature, one optional parameter more. And "a method with
types may override one with none, freely" beside "exactly" does not
say whether an **untyped parameter over a typed one** is allowed. It
must not be: `f-stamp-reaches-untyped.pl`,

    class A { method k(Int $x, ArrayRef[Int] $ys) { ... } }
    class B :isa(A) { method k($x, @rest) { push @{ $rest[0] }, "s"; return "@{ $rest[0] }" } }
    say $o->k(1, [2]);

prints `2 s` under perl and today. Through a `my A $o`, Q4 stamps the
`[2]` `Int`, and `B`'s `push`, in a class with no annotation, faults:
T961's shape. So the strict reading is the sound one, and then **the
price is larger than the text's**: a class with no annotation stops
compiling when a class above it gains a type on a *parameter*, on a
*field with a reader or a writer*, or when a *role* it does gains one
on a method it overrides or a requirement; and `method m($)` over a
typed parameter has no spelling but to name it.

**Amendment.** (a) "... each key a word or a plain string, and every
argument before it one plain value"; (b) "a `//=` or `||=` field or
parameter is not held at the call"; (c) say for each of the five
shapes whether it is refused, and name parameters, fields and roles in
the price.

## 6. A program with no annotation (gap: D365's second rule)

Q2: "Refused, when the receiver's type was written ... a program with
no annotation must compile as it did." Q1 gives `Class->new(...)` a
type, which nobody wrote. `a-new-receiver.pl`, no annotation in it:

    class Shape { method area { return 1 } sub make($class) { return $class->new } method twin { return __CLASS__->new } }
    class Square :isa(Shape) { method side { return 3 } }
    my $debug = 0;
    say Shape->new->side if $debug;
    say Square->make->side;
    say Square->new->twin->side;

perl `3`, `3`, `ran`; the compiler the same. A build that refuses
whatever Q1 typed refuses line 4 (perl would die there, if it got
there), and line 6 if `__CLASS__->new` in `Shape` is a `Shape`.
`c-writer-chain.pl`: `Square->new->set_name("sq")->side`, the writer
`Shape`'s, prints `3`; refused if a writer's call is "the class it is
written in" (finding 2).

`d-fluent-typed.pl`, an idiom with an annotation: `method scale(Num
$by) returns Shape { ...; return $self }` in `Shape`, and
`Square->new->scale(2)->side`. It compiles and prints `3` today. Under
Q1 and Q2 it is refused, there being no type that says "what I was
called on"; the respelling is a variable with no type at every link
of the chain, or `scale` written again in every class below. Worth a
line in `LANGUAGE.md`, and an argument for leaving a method that ends
`return $self` its `returns` unwritten.

**Amendment.** "Written: a variable declared with the type, and the
`returns` of a sub or a method. A `Class->new(...)` receiver is never
refused a method, nor `__CLASS__->new`, nor a writer's result."

## 7. Which receivers have a type (gap)

Q1 lists four. The checker today has a class's type for more
(`a-receivers.pl`, which runs, `1 5 2 3 2 1`): `$nodes[0]` of a `my
Node @nodes` (a `Maybe[Node]`, D376, so Q5's), `make()` of a sub that
`returns Node`, `($m // make())`, `(1 ? $m : make())`, `(shift
@nodes)`. Two builders will differ on each, and Q2 then refuses
different programs. Also to be said:

- A typed variable of the file read in a named sub is an `Any`
  (D373.2), so `$s->side` is refused at the file's level and compiles
  in a sub. Q1 says "read where 25a trusts it", Q2 "when the
  receiver's type was written". Which?
- A receiver whose type is no class: `my Int $n = 5; $n->value`
  (`b-not-objects.pl`: perl dies `Can't locate object method "value"
  via package "5"`, the compiler `fault: not an object`). Refused, or
  left? An `ArrayRef` must be left: an instance with `:repr(ARRAY)` is
  one (T954).
- `$self` in a role's method **as copied into a class**
  (`compose.ts` copies before the type pass reads): "the role it is
  written in", or a copy refuses and stamps by the class it landed
  in, and a role's code is refused for one of the classes that do it.
- `c-forward.pl`, held: a typed receiver above its class's
  declaration runs today.

## 8. Not only `types.ts` (note)

"All of it in `types.ts` and none in the runtime." Q6 (a) is the
parser's (`method name returns Str;` is `expected '{' after the
signature` today) and `compose.ts`'s, which takes a requirement out
and must keep its type and say what met it (finding 3). Q4's stamps
and Q1's tests at the call are the generator's. And **the oracle's own
reading** (D371, D373.10), `t/checks.py`'s `TYPED`, ends `\breturns\s+
TYPE\s*\{`:

    False role Named { method name returns Str; }
    True  role Named { method name returns Str { 1 } }

A role's file whose one annotation is on a requirement is handed to
perl whole. `t/checks.py erasure` will say so when the parser takes
the form; the proposal's "the erasure" line should.

## 9. The table (note)

Every row is as stated: `f9-table/r1.pl` to `r10.pl`, `r9.pl.txt`
(which the compiler does not parse) and `row-10-unerased.pl.txt`.

## 10. The tree (note)

`f10-tree-scan/scan.ts`, the parser and `compose.ts` over 3328 files
of `examples/`, `t/`, `bench/` and `docs/briefs/` that parse alone:
460 with a class, 213 overrides (a class's method, reader, writer or
class method over a parent's or a role's), and **none** whose types
differ from the overridden's. The scan was made to fail first: over
this review's own programs it names 17. So Q3 (a), read strictly,
refuses no program the tree has. Not scanned: a test's modules
(`*.lib`), and Q2's refusals.

## 11. Q2, Q5, Q7, Q8 (notes)

- **Q2.** Besides the fluent chain (finding 6): `$s->draw if $s does
  Drawable`, of a `my Shape $s`, is refused as `isa`'s is, until 25d;
  the text names `isa` alone.
- **Q5.** Held: undef is a fault before anything a type says. Say that
  Q2 and Q4 apply to a `Maybe[C]` receiver as to a `C`.
- **Q7.** Nothing against (a). An instance with `:repr(CODE)` is a
  `CodeRef`, and `$f->(...)` of one stays `Any`.
- **Q8, argued.** The knob shows a hole in Q1 and Q3 only in a program
  that has the shape, and shows nothing of Q2's and Q4's: a wrong
  refusal is a refusal, and a wrong stamp a fault where perl runs,
  which only a `same` test finds. Findings 1 to 4 are one table: who
  gives the method (the class, a parent, a role, a sub-role, a reader,
  a writer, a requirement) against who is over it. Generate that
  table's programs, each with a typed and an untyped side, and hold
  every one to "refused, or runs as perl under the knob".

## Tried, and held

Fact 1: a method tests what it returns and takes, a writer too. A
typed scalar field is of its type whenever a reader can run: no
default names `$self`, and `ADJUST` follows every field. `SUPER::m` and
`$self->&m` name one method. `Class->new` is of exactly the class.
`Maybe[Int]` is under `Maybe[Num]` and `ArrayRef[Int]` under
`ArrayRef`, and not under `ArrayRef[Num]` (`types.ts`'s `sub`), so Q3's
"one under it" needs no rule of its own; though "a return is only
read, so what D377 found of a store does not arise" reads as if it
did, and should say the relation is D366's and D377's unchanged. A
parameter's name once in a chain keeps `new`'s pairs right below the
class written. A `[ ... ]` among `new`'s values is its key's value or
a key, never another field's. The erasure of `returns T;` compiles
under the roles perl, on one line or two.
