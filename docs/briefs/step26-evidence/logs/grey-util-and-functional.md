# LOG: grey-util and grey-functional

check.sh runs used: 5 (util 1 annotated run after the baseline; functional 2: REFUSED, then OK).
Both files end OK, line counts unchanged (114 and 353). Extra probes (not check runs) were compiled by hand
from copies in ../probe to break each annotation on purpose.

## Entries

### 1. grey-functional.pl:347 (a typed `field CodeRef $f` against the tests' bad values)
- where: examples/grey-functional.pl:347 (the refusal), caused by the field on lines 18, 31, 48, 65, 82, 99, 118
- message: `examples/grey-functional.pl:347:27: the field $f of Predicate is CodeRef, and this is an ArrayRef (D368)`
- code: `field CodeRef $f :param :reader;` vs the test `try { Predicate->new(f => []) } catch ($e) {...}`
  (also `Function->new(f => $bad)`, `BiFunction->new(f => 123)`, `Supplier->new(f => undef)` ...)
- cause: OTHER: the class validates its own constructor argument at run time (ADJUST: `ref($f) eq 'CODE'` or
  `Error->throw`), and its tests feed it wrong values on purpose and expect the thrown message. A type on the
  field turns that into a compile refusal (a literal) or an uncatchable type fault (a variable), and the
  message is no longer the library's. The type and the ADJUST say the same thing, and the program's contract
  is the ADJUST's.
- fix: WEAKENED: left all seven `field $f` untyped. (FIXED-ANNOTATION had nothing wider to offer but `Any`;
  REWRITTEN would have meant deleting the ADJUST validation and changing what the tests print.) The refusal
  was right about the code it read; the cost is that the one field that is truly a CodeRef is the one
  field left unchecked. The message was clear (it names the field, both types and the line).

### 2. (no problem) grey-util.pl: everything annotated first time
- where: examples/grey-util.pl:16-110
- message: none, compiled and output matched on the first run
- code: `method defined returns Bool`, `method map (CodeRef $f) returns Option`, `method to_string returns Str`,
  `sub Some ($value) returns Option`, `sub divide (Num $x, Num $y) returns Result`, `my Option $x = Some(100);`,
  `for my Option $o (Some(21), None())`
- cause: n/a
- fix: n/a. Fields `$some`, `$ok`, `$error` and the parameters `$f` / `$value` / `$error` stay untyped on purpose:
  they hold "any value" (Option wraps undef too: `Some(undef)->empty`), and `$f` is "a code ref or a plain
  value" in get_or_else / or_else.

### 3. (no problem) grey-functional.pl: method and `returns` annotations all passed
- where: examples/grey-functional.pl:40-148
- message: none after entry 1
- code: `method and_then (Function $g) returns BiFunction { __CLASS__->new(...) }`,
  `method not returns Predicate { __CLASS__->new(...) }`, `sub numeric (Str $class) returns Comparator`,
  `my (Maybe[Comparator] $numeric_singleton, Maybe[Comparator] $alpha_singleton);` (a class used as a type
  before its declaration, and a typed file variable read in a named sub), `my Num $result = $f->($l, $r);`
- cause: n/a. `__CLASS__->new(...)` is `Any` to the checker, so `returns Function` etc. is tested at
  run time, not proved.
- fix: n/a

### 4. (limit, not met as an error) a method that returns nothing
- where: grey-functional.pl:91, 108 (`method accept($t) { $f->($t); return }`), and `Error::throw` (always dies)
- message (from a probe with `returns Any`): `p.pl:91:47: return; in Consumer->accept, which returns Any: it gives undef where one value is wanted and nothing where a list is (T951); a sub with returns gives one value, return undef; in a Maybe`
- code: `method accept($t) { $f->($t); return }`
- cause: OTHER: no "returns nothing" type; `returns` is "one value". The message is clear about why.
- fix: WEAKENED: left `accept` and `throw` with no `returns`. Writing `returns Maybe[Any]`/`return undef` would
  be a rewrite that says something false.

### 5. (for the better) breaking an annotation on purpose
- where: probes on copies, grey-util.pl:26 / 17 / 22 and grey-functional.pl:74 / 76 / 115 / 200
- messages:
  - `what Option->to_string returns is Int, and this is a Str: a string is made a number by + 0 ...` (compile)
  - `what Option->empty returns is Int, and this is a Bool: a Bool is no Str and no Int here (D366) ...` (compile)
  - `$x2 is Option, and this is a Result (D368)` (compile, `or_else returns Result`)
  - `fault: type: Predicate->not returns Bool, and gave back an object of Predicate at p.pl line 76.` (run time, via `__CLASS__->new`)
  - `fault: type: $numeric_singleton is Maybe[Int], and was given an object of Comparator at p.pl line 141.`
  - `fault: type: the parameter $g of Consumer->and_then is Consumer, and was given a CodeRef at p.pl line 200.`
    (an UNTYPED caller passing a bare sub where a Consumer is wanted: the fault is at the call, not later at
    `$g->accept` as "Can't call method accept on unblessed reference")
  - `the parameter $g of Consumer->and_then is Consumer, and this is an Int (D368)` (typed receiver, compile)
- cause: n/a. Shows the annotations are live, and that typed-library / untyped-caller is checked at the boundary.
- fix: n/a

### 6. (for the better) the checker accepts but cannot see a dead branch
- where: examples/grey-util.pl:22
- message: none
- code: `method or_else ($f) returns Option { Option->new(some => $some) // (ref $f eq 'CODE' ? $f->() : $f) }`
- cause: OTHER: left side of `//` is an object (never undef), so the right side never runs (the porter's bend,
  noted in the tests' comment). `returns Option` states the true behaviour, and the checker neither rejected
  nor warned about the dead `//` right side.
- fix: n/a (not a refusal). Wish, see report.

## Counts by cause
- OTHER (validation duplicated by ADJUST vs typed field): 1 (cost the one refusal)
- OTHER (no void return): 1 (probe only)
- INT-NUM, LIST-RETURN, MAYBE-NARROW, FIELD-NARROW, INVARIANT, TYPED-PLACE, STR-FROM-TEXT, NO-UNION,
  NO-GENERIC, NO-NESTED, NO-RECORD, DUCK-TYPING, MESSAGE-UNCLEAR, MY-MISTAKE: 0 met as errors
- NO-FUNCTION-TYPE: 0 as errors; felt as an absence (`CodeRef $f` says nothing of what it takes or gives)
