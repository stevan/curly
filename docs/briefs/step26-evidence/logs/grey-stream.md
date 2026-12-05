# LOG: annotating grey-stream (examples/grey-stream.pl, library = lines 1-1026)

Final state: `./check.sh grey-stream` reports OK; 1330 lines before and after; tests (1027-1330)
byte-identical to orig; the erased file (`curlyc --erase`) under perl 5.42 prints the expected output
(the only diff is the script path inside one die message). `CURLY_TYPE_CHECK_ALL=1` run also matches.
check.sh runs: 8 (run 1 refused; 2 refused; 3 type fault; 4 OK; 5 OK; 6 refused; 7 OK; 8 final confirm)
plus 1 compile of an experiment copy (alt/role.pl). Probes (probe/): ad-hoc programs = the library + a
snippet, run against the annotated and the original library; they are not check runs.

Annotation volume in the library: fields 49 of 86 typed; method/sub declarations 111, 66 with `returns`;
parameters 25 of 71 typed; `my` in bodies 4 of 19 typed (most `my` are results of untyped calls).

Cause labels used are the brief's; `OTHER:` where none fits.

## A. Met through check.sh (distinct problems, in the order met)

### A1
- where: examples/grey-stream.pl:1310:47 (test); field at :142
- message: `the field $array of Stream::Source::FromArray is ArrayRef, and this is a Str (D368)`
- code: `try { Stream::Source::FromArray->new(array => "not an array") } catch ($e) { print $e }` against `field ArrayRef $array :param :reader;` whose ADJUST validates `ref($array) eq 'ARRAY'` and throws a catchable `Error`
- cause: OTHER: TYPE-VS-VALIDATION (the class already checks its own parameter at run time with a catchable die; the type makes the same check a compile refusal, and where it cannot see, an uncatchable fault; the test feeds a bad value on purpose)
- fix: WEAKENED: `$array` left untyped (line 142). The message was clear; there is no annotation that keeps the program.

### A2
- where: examples/grey-stream.pl:1312:47 (test); fields at :207-:211
- message: `the field $start of Stream::Source::FromRange is Num, and this is a Str: a string is made a number by + 0, and a whole one by int(...) (D368)`
- code: `Stream::Source::FromRange->new(start => "not a number", end => 10)`; the class validates with `/^-?\d+(?:\.\d+)?$/`, i.e. it accepts numeric TEXT ("5")
- cause: OTHER: NUM-STR (the library's number is a numeric string or a number; no type says "numeric text"; also TYPE-VS-VALIDATION as A1). Related to STR-FROM-TEXT.
- fix: FIXED-ANNOTATION to the weakest honest type: `Str $start/$end/$step`, `Maybe[Str] $current`, `method next returns Str`, and `Stream::range(Str $start, Str $end, Str $step=1)`. Checked in probe: `returns Num` on `next` faults for `Stream->range("1","5")` ("returns Num, and gave back a Str"), so Str is the only honest one. The validation stays live (a Str reaches it), the types check nothing here.

### A3
- where: examples/grey-stream.pl:816 (run time; the `[ ... ]` in `concat`), field at :159
- message: `fault: type: an element of a Stream::Source array was given an object of Stream::Operation::Take at examples/grey-stream.pl line 816.`
- code: `field ArrayRef[Stream::Source] $sources :param;` fed `sources => [ map { $_->source } @sources ]`; test 014 concats `Stream->generate(...)->take(3)`, whose `->source` is a Take (an operation Node), not a Stream::Source
- cause: NO-UNION (with DUCK-TYPING): `Stream::Source` and `Stream::Operation::Node` are unrelated classes with the same `next`/`has_next`, used interchangeably as "a source"; the library has no common class, and there is no structural or union type
- fix: FIXED-ANNOTATION by weakening to `ArrayRef` (line 159). Same reason I left all 17 `$source` fields (Buffered, Collect, Every, FlatMap, Flatten, ForEach, Gather, Grep, Map, Match, Peek, Recurse, Reduce, Take, TakeUntil, When, and Stream's) and FlatMap's `$current` untyped from the start. This one is also a "for the better": the run-time stamp caught my wrong annotation immediately; the message names the element and the object but the line is the `[ ... ]` site, not the field.
- experiment (alt/role.pl, not the delivered file): a `role Stream::Pull { method next; method has_next returns Bool; }` put on line 121 (same line as `class Stream::Source`, so the count holds), `:does(Stream::Pull)` on Source and on Node, and `field Stream::Pull $source` on all 17 operations (+ `ArrayRef[Stream::Pull] $sources`, `Maybe[Stream::Pull] $current`) compiles and passes (stdout identical). That is REWRITTEN territory (it adds a declaration the library did not have), so the delivered file keeps the weakening.

### A4
- where: examples/grey-stream.pl:479:30
- message: `$current is Stream::Match, and this is a Maybe[Stream::Match]: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives Stream::Match (D368)`
- code: `my Stream::Match $current = $matcher; ... if ($current->has_next) { $current = $current->next; }` (Match::next is `returns Maybe[Stream::Match]`)
- cause: MAYBE-NARROW (the `has_next` then `next` protocol guarantees non-undef, but a method pair is not a test the checker reads)
- fix: FIXED-ANNOTATION: `my Maybe[Stream::Match] $current` (line 473). The refusal was right and the message told me what to do. Methods on a `Maybe[Stream::Match]` receiver are accepted ("called as a Match").

## B. Found by probing, not by check.sh (the test section never reaches them)

### B1 (real defect, small)
- where: examples/grey-stream.pl:280 (Buffered::has_next); probe/snip_bufreplay.pl
- message: `fault: type: Stream::Operation::Buffered->has_next returns Bool, and gave back an Int at probe/p1.pl line 280.`
- code: `@replay || $source->has_next` after `$buf->start_buffering; $buf->next; $buf->next; $buf->rewind;`: it returns the NUMBER of replayed items (original prints `has_next: 2`), not a boolean
- cause: OTHER: BOOL-FROM-COUNT (a value of the wrong kind: `||` hands on the array's count). `Stream::Source`'s `has_next returns Bool`, kept by every class below it ("a class keeps every declaration above it"), is what exposed it.
- fix: REWRITTEN (line 280): `!!@replay || $source->has_next`. Behaviour change: with a non-empty replay the method now returns 1 (true) instead of the count; not observable through the library's own uses (they test it in boolean context) and not printed by any test; output unchanged. WEAKENED was not an option: dropping `returns Bool` on Buffered alone is refused (a method with no `returns` over one that has it), and dropping it on Source and Node loses the interface. Surprise for the better: an annotation caught a genuine wrong-kind value that the whole test section never reaches.

### B2 (my annotation wrong; invisible to check.sh)
- where: examples/grey-stream.pl:65 (BiFunction::and_then)
- message: `fault: type: the parameter $g of BiFunction->and_then is BiFunction, and was given an object of Function at p_bifunction.pl line 1029.`
- code: `method and_then (BiFunction $g) ...` `$g->apply($f->($t, $u))`: `$g` is applied to the ONE result, so it is a Function (Java's BiFunction.andThen)
- cause: MY-MISTAKE (misread what `$g` is); the test section never calls `and_then`, so check.sh said OK with a wrong annotation in place. Only a run through the method shows it.
- fix: FIXED-ANNOTATION: `(Function $g) returns BiFunction`. The sibling `BiConsumer::and_then ($g)` really does take a BiConsumer (`$g->accept($t, $u)`); I checked each of the 8 `and_then`/`compose`/`and`/`or` by a probe (probe/snip_function, _bifunction, _predicate, _consumer: all agree with the original library).

### B3 (typed validation parameter vs the library's own validation; left in place, a judgement)
- where: examples/grey-stream.pl:22,35,52,69,86,103 (`field CodeRef $f :param :reader;` of Supplier, Function, BiFunction, Predicate, Consumer, BiConsumer)
- message: probe `my $v = "not code"; try { Function->new(f => $v) } catch ($e) { print "caught: $e" }`: annotated `fault: type: the field $f of Function is CodeRef, and was given a Str at ... line 35.`; original `caught: Invalid 'f' parameter for Function: Expected a CODE reference, got: scalar` then `after`. With a literal (`f => "not code"`): `REFUSED: ... the field $f of Function is CodeRef, and this is a Str (D368)`.
- code: the ADJUST of each class throws a catchable `Error`; the sister file `examples/grey-functional.pl` lines 345-352 tests exactly that (`Predicate->new(f => [])`, `Consumer->new(f => {})`, `BiFunction->new(f => 123)`, `Supplier->new(f => undef)`), and would be refused at compile time with these annotations. This program's tests do not, so check.sh is happy.
- cause: OTHER: TYPE-VS-VALIDATION (as A1): a type turns a catchable, tested, library-specific `die` into a compile refusal or an uncatchable `fault:` with a different message and exit status. `try/catch` does not catch the fault (probe: "after" is never printed).
- fix: none applied (kept CodeRef: it is the honest type and nothing here refuses it). Inconsistent with A1 on purpose: A1 failed this program's own tests, B3 does not. If the sister file's tests count, these six would be WEAKENED to untyped.

### B4 (numeric text and computed numbers vs Int)
- where: examples/grey-stream.pl:945 (`take`), :932 (`every`), :565 (`Take::$amount`), :303
- message: `fault: type: the parameter $amount of Stream->take is Int, and was given a Num` (for `my $n = 10 / 2; ...->take($n)`), `... was given a Str` (for `my $n = "3"`, and for `my ($n) = "4 files" =~ /(\d+)/`); same for `every`
- code: untyped caller code of the kind Perl is full of; the original runs all of them (take 5, 3, 4 elements)
- cause: INT-NUM (the first) and STR-FROM-TEXT (the others)
- fix: none applied (kept `Int`): it is what a count is, the doc says exactly this, and the caller writes `int($n/2)`. Noted as the cost: a typed public API of numbers rejects the numeric strings Perl code gets from input.

### B5 (Bool does not take 1)
- where: examples/grey-stream.pl:622 (`field Bool $skippable :param = false;`)
- message: `REFUSED: ...the field $skippable of Stream::Match is Bool, and this is an Int: the Bools are true and false, and what a comparison, ! or defined gives (D368)` for a literal `skippable => 1`; `fault: type: the field $skippable of Stream::Match is Bool, and was given an Int ...` when it comes through the Builder's `%opts` (probe/snip_matchskipflag.pl); `skippable => true` works.
- code: `$builder->followed_by(predicate => ..., skippable => 1)`
- cause: INT-NUM family (OTHER: BOOL-FLAG: the Perl idiom for a flag is 1/0)
- fix: none applied (kept Bool: the author's default is `false`, the 5.36+ boolean, and `Predicate` normalises with `!!` throughout). No test passes it. Noted: this is where an annotated option would refuse a plausible caller.

### B6 (surprises for the better, no problem)
- `has_next returns Bool` on the yada `Stream::Source` / `Stream::Operation::Node` accepted, and then held every `has_next` below it (18 overriding methods, 20 declarations with Source and Node): `method has_next returns Bool { $source->has_next }` on an untyped `$source` is tested at return, and wrong kinds are caught by B1.
- `my (Stream @open, Stream @close);` accepted (a typed list `my`).
- `sub JoinWith($, Str $sep='') returns Stream::Collectors::Accumulator`, with the class declared AFTER its use (line 719 vs 707), and `field Stream::Collectors::Accumulator $accumulator` (line 288), both fine: no forward-declaration problem.
- Negative control: `method test ($t) returns Int` on Predicate (copy) is refused at compile time: `what Predicate->test returns is Int, and this is a Bool ... say which it is to be, ? 1 : 0` (D366/D368): the checker really is reading `!!`.
- Negative control: `Stream->concat($s, 7)` with `Stream @sources` faults at the call ("an element of a Stream array was given an Int"); the original dies later with `fault: not an object`.

## C. Declarations not given a useful type, by cause (not met as a refusal; pre-empted after reading the doc and A3)

- NO-UNION (callable-or-object): 20 parameters of Stream's API take "a CODE ref or a Function/Predicate/Consumer/BiFunction/Supplier object" (`reduce $f`, `foreach $f`, `gather $init $reduce $finish`, `flatten`, `flat_map`, `recurse $can_recurse $recurse`, `every $f`, `take_until`, `when $predicate $f`, `map`, `grep`, `peek`, `on_open`, `on_close`, `generate $f`), plus `iterate`'s `@args`, its two locals `my ($next, $has_next)`, and FromIterator's `$next`/`$has_next` fields: 25 sites.
- NO-UNION / DUCK-TYPING (Source or Node): 17 `$source` fields, FlatMap's `$current`, OfStreams' `$sources` elements, `Stream::source`'s reader: 20 sites (A3).
- LIST-RETURN: `flush_buffer` (`return @temp`), `Accumulator::result` (a list, or a joined string), `Stream::execute`, `reduce`, `foreach`, `collect`, `match`, and the reader `buffer` of an array field; terminal `apply` of Collect, ForEach, Match, Reduce (a list or one value). About 14 methods, all of them the library's public API for results.
- NO-FUNCTION-TYPE: every `field CodeRef $f`, `$finisher`: `CodeRef` says nothing of what the sub takes or gives, so the closures this library is made of (`sub ($t) { ... }`) are unchecked, and so is the call `$f->($t)`.
- "any value" left untyped on purpose (not a limit): `$t`, `$u`, `$arg`, `$op`, `$seed`, `$initial`, `$next`/`$current` of the pull operations, `@buffer`, `@acc`, `@stack`, `$x`/`$candidate`/`$val` locals.
- Typed field with no starting value is refused, so a field set in ADJUST needs `Maybe[...]` (FromRange `$current`: `Maybe[Str]`, honest since it is undef until ADJUST), or an invented default: a mild cost, avoided here by Maybe.
- Callers reaching typed code: every type test sits at the untyped test section's calls; no test of the section faulted once A1-A4 were fixed.
