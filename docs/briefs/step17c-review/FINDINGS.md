# Step 17c, adversarial review: findings

The reviewer did not write the proposal or the referee (2026-12-01).

**What I read:** `CLAUDE.md`; `docs/PLAN.md`, "17c, the proposal (2026-12-01)"; D338 to D340, and D112, D166, D173, D175, D187, D321, D323 as needed; `TRAPS.md`, "Found proposing step 17c" (T829 to T835); all of `tools/repr-referee/` (README, `translate.pl`, `run.sh`, `check.sh`, `t/`). I also read the parts of the runtime and the code generator that the build would touch: `runtime/rt.h` (references, cells, code blocks), `runtime/ref.c`, and `codegen.ts` (`cursub`, `methcall`).

**What I ran:** every statement about perl comes from `/opt/perl-5.42/bin/perl` (5.42.0), run through `tools/repr-referee/run.sh` or directly, and is pasted below. 17c is not built, so the build is read from the proposal and from what 17a's code already does. Where I say what the build would print, that is reasoning, and is labelled so. `check.sh` passes (`13 tests, 0 failed`). On a copy of the referee in scratch space I replayed the README's four breakages, and each turns `check.sh` red:
- `ADJUST`s from the class up: `adjust Sub` missing.
- The code blessed in place: `12CODESupplier`.
- `\@_` for `[@_]`: `v 1 2 1`.
- The scalar held by reference: `sub 100`.

The programs are beside this file. Where a finding compares the referee with a blessed package written by hand, the second program is `NN-name.plain.pl`, as in the referee's own `t/`.

**Count:**
- 2 WRONGs of the proposal's build (2 and 3); 3 is also WRONG in 17a today.
- 1 WRONG of the referee (1).
- 6 lesser points about the referee (4 to 9): five where it refuses or accepts differently from the language, one about its words.
- 2 holes in the decisions (10, 11).

Section 12 lists what held.

## 1. Referee WRONG (high): an empty method gives back 1

`translate.pl` puts `__REPR__::check(...);` first in every method body. When the body is empty, that call is the last statement, so the method returns what `check` returns. That is the value of `die ... unless $self isa $class`, which is true.

perl's class, the hand-written blessed package and the language (D321, with a signature) all give the empty list, and undef for one value. D321 notes that a stub a subclass overrides is common, so this is the case a `same` test will meet first, and its `.expected` would hold the referee's `1`.

`01-empty-method.pl`:
```perl
class Base :repr(ARRAY) {
    method hook () { }
    my method quiet () { }
    method run () {
        my @got = $self->hook;
        my @also = $self->&quiet;
        return scalar(@got) . " " . scalar(@also);
    }
}
my $base = Base->new;
say $base->run;
my $one = $base->hook;
say defined $one ? "defined: $one" : "undef";
```
```
== referee
1 1
defined: 1
exit 0
== by hand (01-empty-method.plain.pl)
0 0
undef
exit 0
== perl class, :repr erased
0 0
undef
== curlyc, :repr erased
0 0
undef
```
The same holds for a body that is only a comment or `;`, and for `method m { }` with no signature. There, perl's class gives the object for a list and undef for one value (D321), the language faults for a list, and the referee gives 1 for both.

**Way out (agree):** end `check` with `return;` so it gives the empty list. Add `01-empty-method.pl` and its `.plain.pl` to the referee's `t/`, then drop the `return;` once to see the test go red.

## 2. Build WRONG (high): `__SUB__` in the code a CODE instance wraps

D340(b) and the proposal say: "The runtime's wrapper is a new code block holding the same function and the same captures ... calling it is calling the original, as `goto &$f` is."

But the language's `__SUB__` is `*self`, "the reference the sub was called through" (`codegen.ts`, `case 'cursub'`). Called through the wrapper, the function's `self` is the wrapper, which is the instance. Under the referee, `goto &$f` leaves `$f` running, so `__SUB__` is `$f`: a plain `CODE`, `==` to `$f`. `__SUB__` is In (D166).

`02-sub-through-code.pl`:
```perl
class Supplier :repr(CODE) {
    method get () { return $self->() }
}
my $f;
$f = sub { return ref(__SUB__) . " " . (__SUB__ == $f ? "f" : "not f") };
my $s = Supplier->new($f);
say $f->();
say $s->();
say $s->get;
```
```
== referee
CODE f
CODE f
CODE f
exit 0
== by hand (02-sub-through-code.plain.pl)
CODE f
CODE f
CODE f
exit 0
```
By my reading (17c is not built), the build as written would print `CODE f`, then `Supplier not f` twice. That program runs, doesn't fault, and differs. Anything that uses `__SUB__` for identity shows it: `blessed __SUB__`, `refaddr`, or `==` against a stored reference. Recursion through `__SUB__->(...)` does not show it, since the function is the same.

**Way out (agree):** make the instance hold the code given, not a copy of its function and captures:
- A CODE instance's block holds one item, the original `CODE` value.
- A call through an instance calls that value, with that value as `self`.
- A wrapped instance (`Consumer->new($supplier)`) unwraps to the innermost code, as `goto` does.

This also means no second copy of the captures to keep in step with any later change to the capture layout. Add the program as a `same` test.

## 3. Build WRONG (high; in 17a today): `isa` of a name that is a reftype

perl's `isa` is true when the name after it is the referent's reftype, whatever the object's class:
- a blessed array `isa ARRAY`;
- a blessed scalar that holds a reference `isa REF`, and not `SCALAR`;
- a blessed sub `isa CODE`;
- an object of perl's `class` `isa OBJECT`.

An unblessed `[] isa ARRAY` is false. The language lets a program declare classes of those names (17a compiles `class ARRAY { }` and `class OBJECT { }`), and its `isa` reads the class chain alone. So the obvious build prints `no` on every line below.

`03-isa-reftype.pl` (abridged):
```perl
class ARRAY { }  class SCALAR { }  class REF { }  class CODE { }  class OBJECT { }
class Stack :repr(ARRAY) { }
class Box :repr(SCALAR) { }
class Thunk :repr(CODE) { }
class Plain { }
...
say "stack isa ARRAY: ", ($s isa ARRAY ? "yes" : "no");
say "box(5) isa SCALAR: ", ($n isa SCALAR ? "yes" : "no");
say "box([]) isa SCALAR: ", ($r isa SCALAR ? "yes" : "no");
say "box([]) isa REF: ", ($r isa REF ? "yes" : "no");
say "thunk isa CODE: ", ($t isa CODE ? "yes" : "no");
say "plain isa OBJECT: ", ($p isa OBJECT ? "yes" : "no");
```
```
== referee
stack isa ARRAY: yes
box(5) isa SCALAR: yes
box([]) isa SCALAR: no
box([]) isa REF: yes
thunk isa CODE: yes
plain isa OBJECT: yes
exit 0
== by hand (03-isa-reftype.plain.pl)
(the same six lines)
```
The last line is already a WRONG of 17a as built, with no `:repr` in it. `03b-isa-object-17a.pl`:
```perl
class OBJECT { }
class A { }
my $x = A->new;
say $x isa OBJECT ? "yes" : "no";
```
```
== perl
yes
== curlyc
no
exit 0
```
Without a class of that name, `$x isa OBJECT` and `$r isa HASH` are refused today, with the message "perl gives false for any other name" (`resolver.ts`, the `isa` case). That claim is already untrue for `OBJECT`. Once there are instances with representations it will be untrue for `ARRAY`, `HASH`, `SCALAR`, `REF` and `CODE` too. It is still a refusal, so not a WRONG.

The referee's own `check` uses `isa`, so it has the same blind spot: in a repr class named `HASH`, its methods take any blessed hash as an instance.

**Way out (refuse):** refuse a class named as any reftype perl can give, beside D177's `Object`, `Role` and `Class`. The candidates are `SCALAR`, `ARRAY`, `HASH`, `CODE`, `REF`, `GLOB`, `LVALUE`, `FORMAT`, `IO`, `VSTRING`, `Regexp` and `OBJECT`; take the actual list from perl, not from here. This also stops `ref` giving `ARRAY` for an object: for `class ARRAY` and `class REF`, perl prints `ARRAY REF` for `ref(ARRAY->new), " ", ref(REF->new)`. Correct the refusal's message as well. Agreeing with perl instead would put a reftype test into every `isa`.

## 4. Referee over-refusal (low): `__CLASS__` in a signature's default

`translate.pl` replaces `__CLASS__` only inside a method's block. In a signature it refuses with "outside a method or ADJUST", but perl's class and 17a both take it there.

`04-class-in-signature.pl`: `class A :repr(ARRAY) { method m ($x = __CLASS__) { return $x } } class B :isa(A) { } say B->new->m;`
```
== referee
translate.pl: 04-class-in-signature.pl:5: `__CLASS__` outside a method or ADJUST
exit 2
== perl class, :repr erased
B
exit 0
```
curlyc on the erased program also prints `B`. **Way out:** replace `__CLASS__` in the signature too, with `(ref $self)`.

## 5. Referee over-refusal (low): a method named `field`

The search for `field` also matches the name after `method`. `05-method-named-field.pl`: `class Rec :repr(HASH) { method field ($k) { return $self->{$k} } }`.
```
== referee
translate.pl: 05-method-named-field.pl:6: class Rec: `field` in a class with a representation
exit 2
```
`perl -c` of the erased program says `syntax OK`, and curlyc compiles it (exit 0). **Way out:** skip the word after `method` (and after `sub`) in that search. `method method` and `method ADJUST` run into the same search.

## 6. Referee over-refusal (low): a header over lines, called "internal"

A replacement may not span a newline. So a brace on its own line, a signature over several lines, or attributes on the next line are all refused with `internal: a replacement over a newline`. All three are common, and the language takes them. `06-header-over-lines.pl`:
```perl
class A :repr(ARRAY)
{
    method sum (
        $x,
        $y,
    )
    {
        return $x + $y + scalar @$self;
    }
}
```
```
translate.pl: 06-header-over-lines.pl:5: internal: a replacement over a newline
exit 2
```
`perl -c` of the erased program says `syntax OK`, and curlyc exits 0. **Way out:** keep the replaced text's newlines at the end of the replacement, so the lines still agree. At the least, name the limit in the message and the README.

## 7. Referee scanner misreads (low; loud each time I tried)

These are In constructs that the scanner reads as something else:
- **`$self->{y}`** (also `{s}`, `{q}`, `{m}`, `{tr}`, `{qw}`): `y}` is read as a transliteration with `}` as its delimiter. A `Point` class meets this at once: `method y () { return $self->{y} }` is refused with ``a `{` with no `}` ``.
- **`->$#*`** (D108, In): `$#` followed by `*` is not taken as `$#`, so the `#` starts a comment to the end of the line.
  - `return $self->$#* }` is refused the same way.
  - With `my $n = $self->$#*; return "$n " . __CLASS__;` on one line, the `__CLASS__` is hidden from the rewrite, and perl says `Cannot use __CLASS__ outside of a method or field initializer expression at lastidx2.pl line 5.`
- **A variable named like a word in the list before `/`** (`$map / 2`, `$split / 2`): read as a pattern up to the next `/`. In my test this hid two methods, and perl said `syntax error at div.pl line 5, near "method name "`.
- **A pattern after `say` or `print`** (`say /}/ ? ...`): read as division, refused with `an unterminated quote-like operator`.

`07-scanner-misreads.pl` has the first two:
```
translate.pl: 07-scanner-misreads.pl:10: a `{` with no `}`
exit 2
```
`perl -c` of the erased program says `syntax OK`, and curlyc exits 0.

I looked for a misreading that yields a translation which runs and means something else, and found none. What gets hidden is either a bracket, which the count catches, or a word perl refuses outside a class (`method`, `ADJUST`, `__CLASS__`). A hidden `->&` call is one perl runs the same way itself. So these are refusals of ordinary programs, with messages that point away from the cause.

**Way out:** read `{WORD}` as a word in a subscript, `->$#*` as one unit, and `$name` as a value whatever its name. If a misreading stays, name it in the message.

## 8. Referee accepts what perl's class refuses (low)

`__CLASS__` in a sub inside a method becomes `(ref $self)` and runs. perl's class does not compile it, and 17a refuses it. `08-class-in-anon-sub.pl`:
```
== referee
A
exit 0
== perl class, :repr erased
Cannot use __CLASS__ outside of a method or field initializer expression at .../08-class-in-anon-sub-erased.pl line 8.
exit 255
```
No `same` test can depend on this while the compiler refuses it. Still, the referee should refuse it, so that a build which fails to refuse it gets caught. **Way out:** refuse `__CLASS__` inside a `sub` within a method's or `ADJUST`'s block.

In the same vein, the referee's `new` takes an instance (`$class = ref $class if blessed $class`), and its own `t/scope.pl` calls `$self->new(100)`. D173 and D340(c) refuse that, and so does 17a: `$self->new: new is called on a class's name (D173)`. So `scope.pl` can never become a `same` test. **Way out:** make the referee's `new` die for an instance, and write the test with `__CLASS__->new(100)`.

## 9. Referee words (low): counts, places, and the temp file

D338 says a method's first argument "is checked as perl's `method` checks it, with perl's words". There are three differences:
- A signature's count includes `$self`, and the check runs after the signature, while perl's class checks the invocant first.
- The non-instance message has no place.
- A warning from the support code names the temp file and the support code's own line, because the `#line` directive comes after the support code.

`09-messages.pl`:
```
== referee
caught: Too many arguments for subroutine 'A::m' (got 3; expected 2) at 09-messages.pl line 7.
caught: Cannot invoke method "m" on a non-instance
== perl class, :repr erased
caught: Too many arguments for subroutine 'A::m' (got 2; expected 1) at .../09-messages-erased.pl line 7.
caught: Cannot invoke method "m" on a non-instance at .../09-messages-erased.pl line 8.
```
And from `10-undef-key.pl`: `Use of uninitialized value $_[0] in hash element at /tmp/repr.4I6Kff line 42.`

The language faults in each of these cases, so those tests are written by hand and none of this reaches an `.expected`. It matters only if a `dies` test is ever refereed this way.

**Way out:** say so in the README, or put `#line` directives into the support code. Fixing the count would take `sub ($self, @rest)`, then the check, then the signature, which is more machinery than it is worth.

## 10. Hole (low): an undef key to a HASH representation's `new`

D340(a) names an odd count and a key given twice; an undef key is neither. The referee warns (naming the temp file, as in finding 9) and keeps the key `""`, so `R->new(undef, 1, "", 2)` dies with `"" twice for "R"`. The language faults on an undef key in any hash: `my %h = ($k, 1)` gives `fault: undef where a string is wanted`. `10-undef-key.pl`:
```
Use of uninitialized value $_[0] in hash element at /tmp/repr.4I6Kff line 42.
Use of uninitialized value $_[0] in anonymous hash ({}) at /tmp/repr.4I6Kff line 44.
Use of uninitialized value $_[0] in hash element at /tmp/repr.4I6Kff line 42.
"" twice for "R"
1
exit 255
```
**Way out:** say in D340 that the keys get D112's faults and the hash's faults, as any hash's keys do (an undef key, a reference as a key). Have the referee die on an undef key, so the fault test and the referee agree on where it stops.

## 11. Hole (low): what the proposal's tests should add

These are not findings against perl. They are cases the test plan does not yet name and the build could get wrong:
- Finding 1's empty method: with a signature, without one, and as a `my method`.
- Finding 2's `__SUB__`, and `Consumer->new($supplier)` (D340(a)'s "an instance whose representation is CODE"), both called and compared with `==`.
- `isa` of a parent across a repr chain, and of a class the instance is not (`$stack isa Record`).

## 12. What held

- **The scanner** on strings, comments, `q`/`qq`/`qw`/`m`/`s`/`tr` with any bracket, `$#a`, `$#{...}`, `$#$x`, punctuation variables, `method => 1`, `class` as a key, `__END__`, and words inside strings and patterns. Every misreading I found (finding 7) was loud.
- **Line numbers:** a `warn` in an `ADJUST` and a `die` in a method on one translated line, and `__LINE__` on another, all name the program's own line.
- **Closures from BEGIN-time subs** over file lexicals agree with the hand-written blessed package. This held in methods, in `ADJUST`s, and in a `my method` (a `my sub` captured by a BEGIN-time method) that changes a file lexical.
- **Order and inheritance:**
  - `ADJUST` order, root first.
  - `return` in an `ADJUST`, which perl 5.42's class also takes.
  - `SUPER::` through a three-class chain.
  - `__CLASS__->new` in a subclass.
  - A method called at the top of the file, before the class's text, through a named sub.
- **Mixing:** an instance held in a 17a class's field with `:reader`; `die` with an instance and `catch`; a program with a role and a repr class, run under the roles perl.
- **The README's four breakages:** each turns `check.sh` red, as above.
- **The build's T829/T830 aliasing:** every way an instance's block could be reached other than through the instance is already refused:
  - `\` on an element, on `${ }`, on a loop's variable and on `$_` (D110);
  - writing to a loop's variable.

  `[ @$r ]`, `{ %$h }`, an array parameter and `sort`'s result are new blocks today: each printed `copy` under both perl and curlyc. So "the class on the block" did not leak in any program I could write.

## What I could not test

The build itself, which does not exist yet. Findings 2 and 3 are reasoning from `codegen.ts` (`__SUB__` is `*self`) and from 17a's `isa` as built (`03b`). I also could not test `make oracle` and `t/checks.py` sending a `:repr` test to `run.sh`, since that routing is not built either.
