# Step 17c as built: adversarial review

The reviewer wrote neither the build nor the referee (2026-12-01). This review covers commits `a93771b3` (D341(c)) and `14836b04` (the build).

**What I read:** `CLAUDE.md`; D338 to D341; "17c, as built" in `PLAN-ARCHIVE.md`; T829 to T839; `LANGUAGE.md`, "Representations"; the review of the proposal (`../step17c-review/FINDINGS.md`), which I did not repeat; the build's diff to `obj.c`, `ref.c`, `rt.h`, `rt.c` (the `blessed` word, the collector, `rt_array_new`), `parser.ts`, `resolver.ts`, `codegen.ts` (`genNew`, `callref`, `cursub`), `compose.ts`, `names.ts` and `t/checks.py`; and all of `tools/repr-referee/`.

**What I ran:** every program here through `node bin/curlyc.ts` (gcc) with `CURLY_GC_STRESS=1 CURLY_GC_POISON=1`, and through `tools/repr-referee/run.sh` under `/opt/perl-5.42/bin/perl`. All but the refused ones were also built with `CURLY_CC="clang -fsanitize=undefined,address -fno-sanitize-recover=all"` and run under the same knobs. Outputs below are pasted from those runs.

## Count

| Kind | Count |
|---|---|
| WRONG (runs, no fault, prints what the referee does not) | **0** |
| Crash, internal error, sanitizer finding or collector problem in a compiled program | **0** |
| Referee bugs: an ordinary program refused or mangled (all loud) | 3 (1, 6, 8) |
| Untrue or misleading refusal messages | 3 (2, 3, 4) |
| Holes in the checks (loud, or a check that passes vacuously) | 2 (5, 7) |
| Cosmetic | 1 (9) |

The build held under every attack I made on it; "What held" lists them. Every finding is a refusal, a referee problem or a message, ranked by how soon a program will meet it.

## 1. Referee (medium): a `}` before `/` is read as the start of a pattern

`translate.pl`'s scanner treats `/` as the start of a pattern after any of `( , = ~ ! { } ; [ ? : & |`. The `}` in that list is wrong after a subscript, so the division in `$self->{n} / 2` opens a "pattern" that runs to the next `/` in the file. Everything in between is blanked from the scanner's view, and here that hides `method third`. A `HASH` class meets this almost at once: `$self->{sum} / $self->{n}`, `@{ $self->{xs} } / 2`. D341(a) fixed `$map /` and a pattern after `say`, but not this case.

`01-referee-brace-division.pl`:
```perl
class Bag :repr(HASH) {
    method half () { return $self->{n} / 2 }
    method third () { return $self->{n} / 3 }
}
my $b1 = Bag->new(n => 12);
say $b1->half, " ", $b1->third;
```
```
== curlyc
6 4
exit 0
== referee
syntax error at docs/briefs/step17c-build-review/01-referee-brace-division.pl line 5, near "method third "
Execution of docs/briefs/step17c-build-review/01-referee-brace-division.pl aborted due to compilation errors.
exit 255
```
With only one `/` in the file, the referee instead refuses with "an unterminated quote-like operator".

I looked for a version that fails silently and found none. As the proposal's review also found, whatever the misreading hides is one of three things:
- a bracket, which the count catches;
- a word perl refuses outside a class (`method`, `ADJUST`, `__CLASS__`);
- a `->&` call, which perl 5.42 runs the same way itself.

So no wrong `.expected` can come of this, but a natural test cannot be refereed.

**Way out:** treat a `}` that closes a subscript as a value. That is a `{` that follows `->`, `}`, `]` or a variable's name, the same test the scanner already makes for `{y}`. A `/` after it is then division. Add the program to the referee's `t/`.

## 2. Message (medium-low): `\@$self` is refused for a reason perl does not have

`parser.ts` refuses `\@$r`, `\@{ $r }`, `\%$r` and `\$r->@*` with "perl makes a list of a reference to each element, which is cut (D110)". perl makes one reference: the one `$r` already is. Only `\(@$r)` makes a list. D339(d) itself says "`\@$self` is the instance itself". A repr class is where a program first writes `return \@$self`.

`02-backslash-deref-message.pl`:
```perl
class Stack :repr(ARRAY) {
    method me () { return \@$self }
}
my $s = Stack->new(1, 2);
my @refs = $s->me;
say scalar(@refs), " ", ref $refs[0], " ", ($refs[0] == $s ? "same" : "diff");
```
```
== curlyc
docs/briefs/step17c-build-review/02-backslash-deref-message.pl:4:27: \ before a dereference: perl makes a list of a reference to each element, which is cut (D110); the reference itself is the reference
== referee
1 Stack same
exit 0
```
Plain perl agrees: `perl -E 'my $r=[1,2,3]; my @l = \$r->@*; say scalar @l; my @m = \@{$r}; say scalar @m'` prints `1`, then `1`.

The message, and the comment above it ("`\$r->@*` and `\@{ $r }` (step 13b): a list of a reference to each element, to perl"), date from step 13b, not 17c.

**Way out:** agree. `\@EXPR` and `\%EXPR` of a reference are the reference itself, and since T829 the class lives on the block, so `ref` and `==` already come out right. If the refusal stays, its message should say what perl actually does ("the reference itself, which `$r` already is").

## 3. Message (low): `isa` of a name no class has, still "perl gives false"

D341(c) ends: "The refusal of `isa` of a name no class has stops saying that perl gives false for it." The reftype names got a message of their own. For every other name, `resolver.ts:833` still says "perl gives false for any other name", and for two names that is untrue:
- perl's `isa UNIVERSAL` is true for every object.
- `isa main::Row` is true for a `Row`.

`03-isa-message-untrue.pl`:
```perl
class Row :repr(ARRAY) { }
my $r = Row->new(1);
say $r isa UNIVERSAL ? "yes" : "no";
say $r isa main::Row ? "yes" : "no";
```
```
== curlyc
docs/briefs/step17c-build-review/03-isa-message-untrue.pl:5:8: isa UNIVERSAL: the program has no class called UNIVERSAL; perl gives false for any other name (17-isa)
== referee
yes
yes
exit 0
```
With the line for `UNIVERSAL` removed, curlyc says `isa main::Row: the program has no class called main::Row; perl gives false for any other name (17-isa)`. Both cases are the same for a 17a object: `Plain->new isa UNIVERSAL` is `1` under perl.

A smaller slip in the same place: `isa Regexp` is refused with "Regexp is a name perl gives as a reftype". It is not: `Regexp` is the class of `qr//`, and the reftype is `REGEXP`. The refusal is right; the reason it gives is not.

**Way out:** say only what is true, for example "the program has no class called NAME (17-isa)". Optionally give `UNIVERSAL` and a `main::` prefix messages of their own.

## 4. Message (low): `:repr()` tells the reader to write `:repr`

```
$ node bin/curlyc.ts -o x 04-repr-empty-brackets.pl     # class Row :repr() { }
04-repr-empty-brackets.pl:3:16: :repr() with nothing in its brackets: write :repr for the field's own name (T434)
$ node bin/curlyc.ts -o x 04b-repr-bare.pl              # class Row :repr { }
04b-repr-bare.pl:3:12: :repr takes its representation in brackets, :repr(ARRAY) (D339)
```
The shared `attribute()` helper gives `:param`'s advice. Following it leads straight to the second refusal.

**Way out:** check for empty brackets on `:repr` in the parser's `repr` branch, before the helper's message. Use D339's words.

## 5. Checks (low, loud): the oracle misses `class Row:repr(ARRAY)`

`REPR_DECLARED` is `^class\s+[A-Z][\w:]*\s[^{\n]*:repr\(`, which needs a blank after the name. curlyc and `translate.pl` both take `class Row:repr(ARRAY) {`.

`05-oracle-no-blank.pl`:
```
== curlyc
2
exit 0
== referee
2
exit 0
```
For this file, `has_repr` is `False`, so the oracle runs perl on the source as written: `Unrecognized class attribute repr at .../05-oracle-no-blank.pl line 3.`, exit 255. That fails loudly, so no wrong `.expected` results, but a correct test cannot be made.

**Way out:** use `\s*` (or `(?=\s|:)`) after the name. The opposite risk is a match where translation is not needed. That is harmless: a file with no class to translate is printed as it is.

## 6. Referee (low, loud): the support code loads `Sub::Util`, `List::Util`, `Exporter` and `XSLoader`

`use Sub::Util ()` in the support code puts those packages into the referee's perl, though a plain run of the program has none of them. A class with a representation named `List::Util` or `Sub::Util` is one curlyc accepts (neither is in `HELD_PACKAGES`). Its methods then redefine XS subs, and `@List::Util::ISA` is still `Exporter`.

`06-referee-loaded-packages.pl`:
```
== curlyc
mine
6
exit 0
== referee
Subroutine Sub::Util::set_subname redefined at repr-referee support line 20.
Subroutine List::Util::sum redefined at repr-referee support line 20.
Prototype mismatch: sub List::Util::sum (@) vs none at repr-referee support line 20.
mine
6
exit 0
```
The warnings make it loud for a `same` test. The inherited `Exporter` is silent, but I could not reach it from the language: `isa Exporter` is refused, because `Exporter` is held. Unlikely in practice.

**Way out:** `translate.pl` refuses a class whose package the support code has loaded. Alternatively, the support code checks at `declare` that `%{"${name}::"}` is empty, and dies if not.

## 7. Checks (low): `check.sh` passes a refuse- or dies- test that names no words

When a `t/refuse-*.pl` has no `# refuse:` line, `want` is empty, and `grep -qF -- ""` matches any message. A `t/dies-*.pl` with no `# dies:` line passes on any die in the same way.

In a copy of the referee, I added `refuse-nowords.pl` (a `field` in a repr class) and `dies-nowords.pl` (`die "anything at all\n"`), neither with a words line. `check.sh` printed `21 tests, 0 failed`. All of today's tests do have their lines, so nothing is wrong now. But per CLAUDE.md, a check should be made to fail on purpose before it is trusted.

**Way out:** fail a test whose words line is missing or empty.

## 8. Referee (very low; moot today): `method isa` loops until perl segfaults

The support code's `check` uses `$self isa $class`. perl's `isa` operator calls an `isa` method the class defines, and that method begins with `check`, so the two call each other.

`07-referee-method-isa.pl`:
```
== curlyc
docs/briefs/step17c-build-review/07-referee-method-isa.pl:4:12: method isa: perl gives the name a meaning of its own, and the method is not what a call of it reaches (D178, T409, T416, T423)
== referee
Deep recursion on subroutine "Row::isa" at repr-referee support line 24.
Deep recursion on subroutine "__REPR__::check" at docs/briefs/step17c-build-review/07-referee-method-isa.pl line 4.
Segmentation fault
exit 139
```
The compiler refuses the method, so no test can reach this.

**Way out:** have `check` use `UNIVERSAL::isa($self, $class)`. Or have `translate.pl` refuse a method named `isa`, `can`, `DOES`, `VERSION`, `DESTROY` or `AUTOLOAD`, as the compiler does.

Also seen and moot: under the referee, a `CODE` instance cannot be perl's sort comparator (`sort $c LIST` dies with "Can't goto subroutine from a sort sub"). The compiler refuses `sort $c ...` anyway.

## 9. Cosmetic: the key-twice fault can cut a character in half

`rt_repr_new` prints at most 200 bytes of a key given twice (`%.*s`). It can cut a UTF-8 character in half and write bytes that are not UTF-8 to stderr.

`08-dupkey-utf8-cut.pl` (key `"a" . ("é" x 150)`, under `use utf8`): curlyc's stderr is 265 bytes, and Python's decoder stops at "invalid continuation byte" at position 233. 17a's `rt_new_args` messages (`obj.c:278-284`) truncate the same way. **Way out:** back the cut up to a character boundary, in one helper both can use.

## What held

Each is a program here; all agree with the referee under the collector's stress and poison knobs, and under ASan/UBSan. The programs are 20 to 43.

- **The class on the block never leaked to a copy.**
  - `[@$self]`, `{%$self}` and `my @c = @$self` are plain containers.
  - So are a method's `return @$self` / `%$self` taken into a `my`, an anonymous sub's returned list, and `map`, `grep`, `reverse`, `sort` and `splice` of an instance.
  - `@$self = sort ...` keeps the class.
  - Writing to an instance never writes to the caller's variables, including ones that live in cells and are captured by closures (20, 21, 25, 31).
- **`ref`, `blessed`, `reftype` and `refaddr` of all four kinds** (22, 34).
  - `REF` comes and goes as a `SCALAR` instance holds a reference, and an instance holding an instance is `REF`.
  - `reftype` is `REF` for an instance holding a 17a object, a `CODE` instance, a sub, a handle, an array or a hash.
  - `isa` and `does` are right with roles in the file, and false for an unblessed reference.
- **`CODE` instances** (23, 42).
  - Calls through `->()`, in a method, with arguments, in list context, recursively through `__SUB__`, and through an instance of an instance.
  - `__SUB__` is the code given; `==` between instances, and between an instance and its code, is false.
  - The original stays `CODE`; an instance of a named sub (`\&named`) works.
  - A capture-free sub shared between instances, as perl shares it.
- **Construction** (24, 27, 36, 39).
  - Flattening of arrays, hashes, slices, ranges, `x`, and calls that give lists or nothing.
  - `undef` values; references as values, shared shallowly as perl shares them.
  - `ADJUST` order across three levels, two per class; dispatch from a parent's `ADJUST` to a subclass's method; a `return` inside `ADJUST`.
  - An `ADJUST` that dies, caught.
  - `__CLASS__`, `__CLASS__->new` and `SUPER::` through three levels; a `sub` class method's `$class->new` on a subclass.
  - Every count fault of `SCALAR`, `CODE` and `HASH`, a key twice (`1` and `1.0`), and an undef or reference key all fault before any `ADJUST`. The fault messages name the call's line.
- **The compiler.**
  - A class used before its text.
  - A subclass of a repr class in a file with a role, with `my method`, `->&`, `sub`, and `ADJUST` in both (33, 40).
  - `My::Stack::Deep`.
  - Instances in 17a fields, through `:reader`.
  - Every refusal I probed, each with a true message apart from findings 2 to 4: `:repr` with `:isa` in either order, `sub new`, `method new`, `method DESTROY`, `method isa`, `->can`, a lexical method on another object, `$self` assigned, a `my` in the class block, a `sub` and a `method` of one name across the hierarchy, `class UNIVERSAL`, `class Exporter`, and `__CLASS__` in an anonymous sub.
- **The collector.**
  - Self-cycles through an instance; hashes holding themselves and closures over themselves; recursive `CODE` instances.
  - 200,000 iterations of cyclic instances of all three container kinds under `CURLY_HEAP_CAP=2000000` (43).
- **The runtime's single call path.** `rt_code` is the only way code runs through a reference: `callref`, and `RT_CODE_FN` nowhere else. Every block comes from `rt_array_new`, which clears `blessed`. Nothing copies a block's struct or takes another block's storage.

## What I could not test

- clang on a Mac (only Linux gcc and clang here).
- The whole `make test`, `make sanitize` and `make golden-clang`. I ran eight of the step's golden tests through `t/run.sh` (all ok), and my own programs under ASan/UBSan.
- `make oracle` writing a new repr test's `.expected`: I added nothing to `t/`. I checked `has_repr` by importing `t/checks.py` and reading the routing code, not by an end-to-end oracle run.
- A `dies` test through the referee: none exists, and the language faults where the referee dies, in every case I found.
