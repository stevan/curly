> **How this file came to be here.** The reviewer's harness refused it
> the write of this file, so it returned the text, and the builder saved
> it below this note, tidied only in layout. Every program beside it
> (`NN-name.pl`, the roles perl's output in `NN-name.out`, Curly's at the
> review in `NN-name.curly`) was rerun under the roles perl before this
> file was committed, and printed what its `.out` says; each is a row of
> `briefs/claims17.py` (`B17b-NN-name`, rerun as `claim.pl`, so its lines
> are one later than the file's). The findings are T827 and T828, and the
> lesser ones are in `TRAPS.md` with them, answered by D337; every program
> is now refused, with a message that says what perl does.

# Step 17b, the build: an adversarial review

A reviewer who did not write the build, 2026-12-01. The task was to find programs that compile, run without a fault, and print what the roles perl (`/opt/perl-5.42-roles/bin/perl`, D334) does not, and programs that crash the compiler or give C that does not compile.

## What was read

`CLAUDE.md`. In `docs/DECISIONS.md`, D332, D333, D335 and D336. The trap rows T401 to T435 and T799 to T826, found by grep. All of `compiler/src/compose.ts`. The 17b parts of `resolver.ts`: `fields`, the origins, the `class` statement, and the refusals that name a role. In `codegen.ts`: `does`, making the roles at program start, and the method call. In `runtime/obj.c`: `rt_role_new`, `rt_class_does` and `rt_does`. The tests `t/4300`, `t/4317` and `t/4318`, and the names of the other `t/43*` tests.

## What was run

About 120 small programs, each under the roles perl and under Curly with `CURLY_GC_STRESS=1` and `CURLY_GC_POISON=1`, outputs compared. A few were also compiled with clang, and they agreed wherever gcc did. They covered:

- ADJUST and field order with sub-roles, diamonds, a role reached twice, and parents with roles
- `:param` through roles and parents, including `:param(name)`, `//=` and `||=`
- readers and writers of role fields, renamed, on arrays and hashes, and meeting requirements
- requirements met by readers, parents and sibling roles; overrides and conflicts
- `does` beside `&&`, `||`, `//` and `?:`, after `unless`, in `map` and `grep`, on undef and subclasses, and before the role is declared; its value in numeric, string, `x` and `sprintf` contexts and under negation
- closures over role fields in methods, defaults and ADJUST, nested, and kept after the objects are gone
- `my method`s of one name in a role and a class, or in two roles
- `__CLASS__` and `__CLASS__->new` in a role
- the checker's walks through role copies: a concatenation, a list, an index or a `foreach` whose later part calls a role method, a required method, a `my method`, a writer, a closure in a field, or `__CLASS__->new` that changes what an earlier part read
- one role at many offsets, in arrays and hashes of objects sorted by a role method
- an unused role's method beside a class's method of the same name in every context
- `new`, `DESTROY` and `import` in roles; role names with `::`; class methods beside roles

No compiler crash and no C that failed to compile was found.

## Findings

### WRONG

1. **A role's `my method` uses the role's field where the roles perl uses another (`01`, `02`, `03`).** The roles perl compiles a role's `my method` with the field's place in the role, and never moves it when the role is composed. Public methods, readers, writers, defaults, ADJUST and closures are all moved; only `my method` is not.
   - `01`: `C :does(A, B)` gives perl `A's field` and Curly `B's field`.
   - `02`: below a parent, the `my method` writes the parent's field. Perl prints `changed / B's field / changed`, Curly `changed / changed / P's field`.
   - `03`: a sub-role behaves the same as `01`.
   - Way out: refuse a role's `my method` that names its role's fields (always, or only where those fields would not come first in the class), or mend `tools/perl-roles/` as D336 did and then agree.
2. **A field default before a same-named field (17a's, reaching roles; `04`, `05`).** Plain perl 5.42 agrees with the roles perl here. A default that names a file `$x` above field `$x` makes every later default naming `$x` read the file variable.
   - `04`: `my $x="file"; class C { field $p1 = $x; field $x = "field"; field $q1 = $x; method m { $x } ... }` gives perl `file file field` and Curly `file field field`.
   - `05`: the role version gives perl `file`, Curly `role`.
   - Way out: refuse a field named as a file variable that a default above it, in the same origin, names. Add a trap row for 17a.

### Lesser

3. **`__CLASS__->build(3)` in a role (`06`).** Perl gives `3 30 D`. The refusal says "neither class R nor a class below it has no class method called build". That is false, since the classes that do R have `build`, and it has a doubled negative (`resolver.ts:1019`).
4. **A class's `sub mm` beside a role's `method mm` (`07`).** The refusal claims perl warns and "takes the last". The roles perl gives no warning and quietly takes the role's method.
5. **A reader and a method `x` in one role (`08`).** The refusal says perl "takes the last". Perl takes the reader, which is declared first.
6. **`my $x` beside a role's field `$x` (`09`).** The message says "a class with a field $x"; the field is the role's.
