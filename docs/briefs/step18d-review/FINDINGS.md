# The adversarial review of step 18d's proposal (2026-12-02)

A reader who did not write the proposal (`PLAN.md`, "18d"), given it,
D350, D344, the referee (`t/oracle/importer.pm`) and perl 5.42, asked for
a program the rules accept and perl prints otherwise. The build was
under way as it read, so it also ran some two hundred programs with
imports through perl and the compiler. Each directory here holds a
finding's files; `cmp.sh DIR` runs both. What each means is its row of
`TRAPS.md`, "Found by the review of step 18d's proposal".

| Finding | Kind | Directory | Trap |
|---|---|---|---|
| 1. A sub called `_` in a package is `main::_` to perl, whatever the package; exported, the import comes by accident and perl warns | WRONG, and in 18a before imports | `u3/`, `u2/` | T888 |
| 2. A module of the program's called `B`, and any `:export`: the referee's own `require B` found the program's | WRONG by the referee | `k1/` | T889 |
| 3. A `method`, a `my method`, a class's `sub` or a role's method with an import's name, in any class of the file | refused by the build; the proposal named `sub` alone | `a1/`, `g4/` | T881 |
| 4. An import named for a class: `Point->new` is the import's value's `new` | refused by T407 and T876, program-wide; the proposal did not say | `b1/` | T890 |
| 5. A module with no package line and an export; a link `Bb.pm` to `A.pm`, both used | refused by the build; the proposal's table had one shape of three | `p4/`, `y1/` | T883 |
| 6. A class above the `use` whose method calls the import | cannot be written: D344.2 puts `use` above every declaration | `q2/` | T885 |

Also found, and in the proposal now: a number after the name is a
version or a name by how it is spelled, and all are refused; a string in
a list is compared after its escapes are read; the quiet of a name
imported twice is the referee's `no warnings 'shadow'`; the oracle's
test for `:export` read only a sub at the start of a line; a test with
`:repr` and an import has no referee, the translation being of one file
(D338); and on a file system that folds case a module `Importer.pm`
would be the referee's.

No finding in: the forms of a call (`&ok`, a bare `ok 1`, `sort ok @x`,
all refused before), fifty-seven spellings of a list, forty-three odd
names for an export (`can`, `VERSION`, `new`, `a`, `b`, `Test`), a
label, a hash key or a `=>` of an import's name, context, and a role of
another file that imports a name its composer's file imports from
elsewhere.
