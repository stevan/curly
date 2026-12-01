> **How this file came to be here.** The reviewer's harness blocked its
> write of this file, so it returned the text and left its programs on
> disk; the proposer saved the text below this note, tidied only in
> layout. Every program beside it (`NN-name.pl`, with `NN-name.out`) was
> rerun before this file was committed, under the roles perl
> (`04-class-17a-late-my` under perl 5.42.0): all 51 printed what their
> `.out` says. Each is a row of `briefs/claims17.py` (`R17b-NN-name`,
> rerun as `claim.pl`, so its lines are one later than the file's). The
> findings are T813 to T826 in `TRAPS.md`, answered in `PLAN.md`, step
> 17, "What the review of 17b found": findings 3 to 16 by D335, the
> builder's defaults; findings 1 and 2, the diamond, by D336, which mended
> the roles perl to compose a role reached by two paths once. **So the
> `.out` files of `01-*`, `02-*` and `09-class-field-subrole-field`, and
> their rows, are now the mended perl's**; what the reviewer saw of the
> branch before is quoted in the text below, and in `TRAPS.md`.

# Step 17b, adversarial review: findings

I am a reviewer who did not write the proposal (2026-12-01).

**What I read:** `CLAUDE.md`; `docs/PLAN.md`, step 17, "What the review found" and "17b, the proposal (2026-12-01)"; D171, D172, D178, D187, D323 and D332 to D334; T420, T421, T433 and T799 to T812; the `roles=True` rows of `docs/briefs/claims17.py`; and `compiler/src/resolver.ts` where 17a reads a class (lines 260 to 440 and 780 to 800).

**What I ran:** 17b is not built, so the proposal is read as text. Where the text is silent, I read it as the obvious build on 17a's code. Every statement about perl comes from a program run under the roles perl, `/opt/perl-5.42-roles/bin/perl`, except `04-class-17a-late-my`, which was run under `/opt/perl-5.42/bin/perl`. I also ran the current compiler on that program and on two `isa` programs, to see what 17a already does.

The programs are beside this file, as `NN-name.pl` with `NN-name.out` (stdout, then stderr, then `exit: N` when it is not 0). Each begins `use v5.42; use experimental 'class';`, so its code starts at line 2. NN is the finding's number; the `17-*` programs are the probes that found nothing.

**How the findings are arranged:**
- 1 to 6 are WRONGs. Findings 5 and 6 come from the obvious build where the text names only part of what perl does.
- 7 is an ambiguity that is WRONG if built the cheap way.
- 8 to 16 are lesser points: over-refusals, rules to state, and gaps in the test plan.
- 17 lists what I attacked and found right.

## 1. WRONG: the roles perl composes a role reached by two paths twice, not once

D332(a) and the proposal both say a diamond is composed once ("A role reached by two paths is composed once", citing `17b-diamond`). The roles perl composes the role once per path. The instance gets two copies of its fields, and each default and each `ADJUST` runs twice.

`17b-diamond` showed only that a method reached twice is not a conflict. T800 (a diamond's `:param` reported "missing") is the same doubling seen from the other side: the first copy takes the argument, and the second finds it gone.

`01-diamond-defaults.pl`:
```perl
my $l = ""; sub t($s) { $l .= "$s "; 1 }
role B { field $b = main::t("B.f"); ADJUST { main::t("B.adj") } }
role L :does(B) { field $lf = main::t("L.f"); ADJUST { main::t("L.adj") } }
role R :does(B) { field $rf = main::t("R.f"); ADJUST { main::t("R.adj") } }
class C :does(L, R) { field $c = main::t("C.f"); ADJUST { main::t("C.adj") } }
C->new; say $l;
```
The roles perl prints:
```
B.f L.f B.f R.f C.f C.adj L.adj B.adj R.adj B.adj 
```
The proposal prints `B.f L.f R.f C.f C.adj L.adj B.adj R.adj`, give or take where it places the single copy.

The same happens when a role and its own sub-role are named side by side. D333 does not refuse this; it refuses only `:does(R, R)`.
- `01-role-and-its-subrole.pl`, `class C :does(L, B)` with `L :does(B)`, prints `B.f L.f B.f C.f C.adj L.adj B.adj B.adj`.
- A role with only an `ADJUST` (`01-diamond-adjust-only.pl`) prints `L B R B`.
- Both copies are live, and B's methods see the second. In `01-diamond-two-fields.pl` a counter default gives `2 2`, then `12` after `inc`.
- Only a literal `:does(B, B)` is collapsed: `01-does-twice-direct.pl` prints `B.f` once.

**Way out:** refuse a role that a class reaches by two paths, whether through two roles or through a role and one of its sub-roles. D333 already refuses a role that a parent does (T802) for the same reason. Agreeing with perl would mean two copies of the fields, with the methods bound to the last.

A narrower refusal would at least have to cover a role reached twice that has, or does a role that has, a field or an `ADJUST`. Finding 2 shows that a methods-only diamond is WRONG too, so I recommend refusing every diamond. D332(a) and the proposal's bullet need correcting, and `17b-diamond` needs a row that shows the doubling.

## 2. WRONG: through a diamond, the method that wins depends on the order of `:does`

These roles have methods only, with no field and no `ADJUST`. L overrides the shared role's `m`; R does not.

- `02-diamond-override-LR.pl`, `class C :does(L, R)`, prints `L`.
- `02-diamond-override-RL.pl` prints `B`:
```perl
role B { method m { "B" } }
role L :does(B) { method m { "L" } }
role R :does(B) { }
class C :does(R, L) { }
say C->new->m;
```
- `02-diamond-both-override.pl`, where R also overrides, dies with a conflict between L and R.

The proposal flattens C's roles to B, L and R, "once each". Any rule that gives `L` for `:does(L, R)` gives `L` for `:does(R, L)` too, where perl prints `B`. To agree with finding 8's plain override, the build must either give `L` there or refuse.

**Way out:** finding 1's refusal of every role reached by two paths. If finding 1 is narrowed to roles with state, then at least refuse a diamond in which any role on one path defines a method with a name the shared role has.

## 3. WRONG: a role that no class does is never compiled

The proposal compiles a role's code only as copies into each class that does it: "for each class ... a new class node whose body has each role's fields and subs copied in. The resolver then sees a class". A role that no class does is copied nowhere, so nothing reads it.

`03-unused-role-undeclared.pl`:
```perl
role R { method m { $nope } }
say "hi";
```
The roles perl prints:
```
Global symbol "$nope" requires explicit package name (did you forget to declare "my $nope"?) at 03-unused-role-undeclared.pl line 2.
Execution of 03-unused-role-undeclared.pl aborted due to compilation errors.
exit: 255
```
The proposal prints `hi`.

The same goes for two other errors perl finds as it compiles the role:
- A field named above its declaration (`03-unused-role-field-later.pl`).
- Two sub-roles with a field of one name (`03-unused-role-field-conflict.pl`). Perl checks this when the role is declared, whatever does it, and prints `Role composition errors in "L":` / `  - Field '$x' conflicts between "A" and "B"`, exit 255.

A method conflict between a role's sub-roles is not checked until a class does the role. `03-unused-role-method-conflict.pl` prints `hi`, and the proposal agrees there.

**Way out:** read every role once in its own right, in its own scope (finding 4), whether or not anything does it. Run on each role the checks perl runs at a role's declaration.

## 4. WRONG: a role's code copied into a class sees the class's scope, not the role's

17a reads a class's body at the class's place in the file. The current compiler refuses `04-class-17a-late-my.pl` with `$late is not declared: my $late`, as perl does. A role's method copied into a class node is read at the class's place too, so it sees a file `my` declared between the role and the class.

`04-role-scope-late-my.pl`:
```perl
role R { method m { $late } }
my $late = 5;
class C :does(R) { }
say C->new->m;
```
The roles perl prints:
```
Global symbol "$late" requires explicit package name (did you forget to declare "my $late"?) at 04-role-scope-late-my.pl line 2.
:does attribute requires a role but "R" is not one at 04-role-scope-late-my.pl line 4.
exit: 255
```
The proposal prints `5`.

The order of items inside the role raises the same question. If compose puts a role's fields ahead of its methods, which is the instance order the proposal describes, then a method written above a field would see it. `04-role-field-after-method.pl` dies in perl.

**Way out:** resolve a role's names at the role's place, against the file scope as it stands there and in the role's written order. The per-class copies then change only the places.

## 5. WRONG: a role's name is called as a sub at `does` when a sub of that name is in reach

T810 records that `does` takes an expression on its right. A bareword there that names a sub of the current package is a call of that sub.

17a's checks for the class forms are T425 (no method named as a class, nor `N` of `C` beside `C::N`) and T407 (no class named as a sub). They look only at classes: `classOf.has(b.name)` and `called.has(c.name)` in `resolver.ts`. The proposal says only that "a role's name obeys a class's ... and shares their names", which reads as rules for the role's own name.

`05-sub-named-as-role.pl`:
```perl
role R { }
class C :does(R) { }
sub R { "Q" }
say((C->new does R) ? 1 : 0);
```
The roles perl prints `0`; the proposal prints `1`.

`05-method-named-as-role.pl` (`class C :does(R) { method R { "x" } method t { ($self does R) ? 1 : 0 } }`) makes perl die:
```
Cannot invoke method "R" on a non-instance at 05-method-named-as-role.pl line 3.
exit: 255
```
The proposal prints `1`. Perl also dies in these cases:
- `05-role-method-named-as-role.pl`: the role's own method is named `R`.
- `05-method-N-beside-role-C-N.pl`: a method `N` in class `C` beside a role `C::N`. This dies even in `main`.
- `05-class-method-named-as-role.pl`: a class method named `R` gives `Too few arguments for subroutine 'Q::R'`.

**Way out:** refuse as T425 and T407 do for classes. No program sub, method, reader, writer, `my method` or class method may be named as a role, and no `N` in `C` beside a role `C::N`.

## 6. WRONG: a class's writer beside a role's method is a conflict

D333 names one exception to "a class's own method over a role's": a class's reader beside a role's method is a conflict (T804). The roles perl treats a writer the same way. It also treats a class's reader or writer beside a role's reader or writer as a conflict.

`06-class-writer-role-method.pl`:
```perl
role R { method set_x($v) { "role" } }
class C :does(R) { field $x :writer = 1; }
say ref C->new->set_x(5);
```
The roles perl prints:
```
Role composition errors in "C":
  - Method 'set_x' conflicts between "R"
exit: 255
```
Built as written, the class's writer counts as its own method and wins, so the program prints `C`.

`06-class-reader-role-reader.pl` and `06-class-writer-role-writer.pl` die with the same conflict. A build that takes "a role's method" to exclude a role's reader would print `class` for the first.

The other way round, the class wins, as T804 has for a reader: `06-role-writer-class-method.pl` prints `class`.

**Way out:**
- Refuse a class's reader or writer beside a role's method, reader or writer of the same name.
- A class's method beside any of those wins.

## 7. Ambiguous, and WRONG if the copies share nodes: one role at two offsets

"The pass makes new nodes" can be read as a new class node that holds the role's own nodes. The resolver keys everything by node identity: `of: Map<Expr, number>`, `calls`, `targetsOf`, `itemOf`, and `fnOf = subs.indexOf(b) + 1`. Shared nodes would get one answer, the last class's.

`07-role-at-two-offsets.pl`:
```perl
role R { field $r = "r"; method get { $r } method set($v) { $r = $v } }
class P { field $p = "p"; method p { $p } }
class C :isa(P) :does(R) { }
class D :does(R) { field $d = "d"; method d { $d } }
my $c = C->new; my $o = D->new; $c->set("c"); $o->set("o");
say $c->get, $c->p, $o->get, $o->d;
```
The roles perl prints `cpod`. With shared nodes, one of the two classes reads its neighbour's slot.

**Way out:**
- Say that the copies are deep.
- Make this program a `same` test. No program in the plan puts one role at two offsets.

## 8. Lesser: a role's own method over its sub-role's is not said

The roles perl prints `L` in all four of these:
- `08-role-overrides-subrole.pl`: the role overrides its sub-role's method.
- `08-role-resolves-subroles.pl`: `role L :does(A, B) { method m }` resolves its sub-roles' conflict.
- `08-role-reader-over-subrole-method.pl`: the role's reader beats its sub-role's method, unlike a class's reader (T804).
- `08-subrole-reader-role-method.pl`: the role's method beats its sub-role's reader.

Read literally, the flattened rule refuses all four as "a method in two roles". That is allowed, but it is the ordinary way to specialise a role.

**Way out:** say which is meant. Either refuse these, or compose each role over its sub-roles with the role's own method winning, which agrees with all four, and keep finding 2 refused.

## 9. Lesser: perl checks field conflicts against the direct roles only

- `09-class-field-subrole-field.pl`: the class's field `$x` beside its role's sub-role's field `$x` is no conflict to perl, which prints `12`. The proposal refuses it, which is allowed but should be said.
- `09-role-field-subrole-field.pl`: a role's field beside its own sub-role's field is a conflict, raised at the role. That belongs with finding 3.

## 10. Lesser: 17a's guard would refuse a `my` that a role's field does not hide

`guardName` in `resolver.ts` reads every field in the class's body. Over a composed body it also sees the role's fields, which the class's own code cannot see. Perl runs both of these:
- `10-my-beside-role-field.pl` prints `6`.
- `10-role-my-beside-class-field.pl` prints `5`.

**Way out:** the guard should take only the fields of the code's own origin. Otherwise whether a role compiles depends on the class it is put into.

## 11. Lesser: a required method and a class method of its name is not "refused already"

T809's way out says this case is refused already by D323. D323's check, `classes.some(k => k.methods.has(...))`, does not see a required `method v;`. Perl runs `11-required-by-class-method.pl` and prints `sub`.

**Way out:** state that a requirement is met only by a method or a reader, and never by a class method, and refuse otherwise.

A class's writer also meets a requirement to perl (`11-required-by-writer.pl` prints `1`). The proposal's list leaves writers out, so it refuses this; that is allowed, but should be said.

## 12. Lesser: a role reading its sub-role's field compiles in perl, as undef

`12-subrole-field-read.pl` prints an empty line with `Use of uninitialized value in say`. This is a bug of the branch's. The proposal's origin rule refuses it, which is right; give it a row in the refusals' table.

## 13. Test plan: the origin rule where getting it wrong is silent

`17b-field-private` covers the case where getting the rule wrong would compile what perl refuses. These two cover the cases where getting it wrong would print something else, and both should be `same` tests:
- `13-file-var-role-field.pl` prints `rolefile`.
- `13-file-var-class-field.pl` prints `fileclass`.

## 14. Lesser: "a role a parent already does" must compare both sides' full sets

Through a sub-role, perl doubles in both directions:
- `14-parent-does-subrole.pl` (`P :does(B)`, `C :isa(P) :does(L)`, `L :does(B)`) prints `B.f B.f B.a B.a`.
- `14-parent-subrole-does.pl` (`P :does(L)`, `C :isa(P) :does(B)`) prints the same.

The check should compare full sets on both sides, sub-roles included (`CLASS_DOES`).

## 15. Lesser: `does` beside a named unary operator, and of an array

- `15-does-named-unary.pl`: `ref $o does R` prints `y` and `defined $o does R` prints `n`.
- `15-does-array.pl`: `@a does R` prints `0`.

The proposal makes each of these a fault, which is allowed. 17a already parses `defined $u isa C` as perl does; I ran it, and both print `n`. These should be fault tests, written by hand.

## 16. Lesser: `method m;` beside `method m { ... }` in one role

Perl accepts it: `16-required-and-defined.pl` prints `def`. Say whether D333's "a method twice in a role" covers it.

## 17. What I attacked and found right

- **T799's orders**, checked deeper than the claims, are D332(a) as written:
  - `17-order-parent-subrole.pl` prints `SP.f RP.f P.f RC.f C.f P.a RP.a SP.a C.a RC.a`.
  - `17-order-interleaved.pl` prints `R.f1 R.f2 C.f C.a1 C.a2 R.a1 R.a2`.
- **`:does` written before `:isa`** changes nothing (`17-does-isa-order.pl`).
- **`SUPER::` with a role and a parent**: `17-super-role-parent.pl` prints `CP Pn DRn`, which agrees with the proposal's tables.
- **Requirements** met by another role's reader, or by the class: `17-required-reader-other-role.pl` prints `57`.
- **A role's reader or method beats a parent's**: `17-reader-vs-parent.pl` prints `role role`.
- **`does`**:
  - Its values are `isa`'s: `17-does-values.pl` prints `[1][][]`.
  - It sees a parent's role's sub-role: `17-does-inherited-subrole.pl` prints `11`.
  - It works above the role's declaration (run, not kept as a file).
- **D172 and shapes**: I found no program where a role makes a call's shape differ from 17a's.
- **`my method` and `->&`, closures over a role's field, `__CLASS__`**: the claims' rows hold under per-class copies.
