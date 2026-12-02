# The census's programs that use `bless`

A survey for the proposal of packages as classes (withdrawn for step
18c, D343; `PLAN-ARCHIVE.md`, "Withdrawn: packages as classes"), 2026-12-01, at Stevan's asking: every
program of `t/census/by-design/` and `t/census/run/` with `bless` in it,
187, each compiled for the compiler's first refusal today, and read by
`scan.py`'s patterns for what else it has. `programs.tsv` is the result,
one row a program.

**A reading by patterns**, not a build: a count of "what stays out" is
an upper bound on what would compile, and says nothing of faults at run
time (`son-audit/al/c07.pl`, which would pass the reading, prints an
object as a string, D112's fault). Each pattern was looked at by hand on
its matches; `our @ISA` is counted as a parent's declaration, the
proposal's second spelling, not as a package variable.

## What it found

- **Where they come from**: 154 are perl5-son's audit probes (one-line
  programs that each try one corner of Perl), 21 its corpus, 6 pvm's,
  3 perlonjava's, 2 Chalk's, 1 more of perl5-son's. Few are object
  code as people write it.
- **What stops them first today**: `@_` (93: `shift`, `$_[0]`, a sub
  with no signature, D17), `package` (48, step 18 not built), `bless`
  (22), `use Scalar::Util` (5), `DESTROY` and `AUTOLOAD` (4), and others.
- **104 use `@_`**: the port rewrites each sub with a signature, D17's
  rule and not this proposal's. The idiom `bless {...}, shift` (103) is
  `sub new ($class, ...) { bless {...}, $class }` after it, which the
  proposal's third restriction takes.
- **How they bless**: 165 bless a reference made on the spot, as the
  proposal's first restriction asks; 30 bless one already held, almost
  all to re-bless an object on purpose (`bless $o, "K"`), which it cuts;
  none uses one-argument `bless`; 7 use `ref($x) || $x`.
- **At most 87 of the 187 have nothing else that stays out**, with
  `package`, the proposed `bless`, one parent and a signature rewrite.
- **What the other 100 have**: re-blessing (30), `DESTROY` (23), a
  package variable (22), `$obj->$method` (11), `ref($x) || $x` (7),
  `can` (6), `AUTOLOAD` (6), `tie` (5), a module (5), `local` (4), the
  `isa` method (4), `use overload` (4). For 70 it is the only one:
  re-blessing 21, `DESTROY` 19, a package variable 11, `$obj->$method`
  8, `tie` 4, `use overload` 4, and six others.
