# LOG: grey-executor, annotated with Curly's types

Workspace: a scratch directory, `executor/` (the agent's; path removed)
File: examples/grey-executor.pl (3137 lines before and after; 181 lines changed; lines 1482-3137, the tests, identical to orig/).
Final state: `./check.sh grey-executor` is OK. The annotated file, erased with `curlyc --erase`, runs under perl 5.42 and prints the expected output.

Scope: lines 1-668 (function objects, Executor, ScheduledExecutor, Promise, promise_wrap) and then the Flow library 669-1481.
NOTE: this program's tests (003, 006, 007, 019-021, 031, 032) never touch the Flow library. grey-flow.pl and grey-flow-more.pl
have the same library lines 1-1481 (checked with diff: only the first comment line differs). To exercise my annotated Flow
library at run time I built, in build/smoke/ (not in examples/), my annotated lines 1-1481 + the sibling files' lines 1482-end,
and ran them against the siblings' .expected (`build/smoke.sh`). Both are OK. Entry 12 below came out of that.

Check runs: 23 `./check.sh grey-executor` runs (budget about 40), plus 6 runs of the two sibling programs, plus about 15 one-off
mutation compiles on a scratch copy (build/mut.pl) to read messages and to make the annotations fail on purpose.

---

## Entries (problems met, in order)

### 1. override of a typed method with a bare `return;`
- where: examples/grey-executor.pl:424 (`ScheduledExecutor::tick`), parent at :202
- message: `class ScheduledExecutor: the method tick, its own, has no returns, and class Executor's tick returns Maybe[Executor]: what a class ends with keeps to every declaration it is under (D385); write returns Maybe[Executor], or a type under it`
  then (after I added the `returns`): `return; in ScheduledExecutor->tick, which returns Maybe[Executor]: it gives undef where one value is wanted and nothing where a list is (T951); a sub with returns gives one value, return undef; in a Maybe`
- code: `method tick { return unless @timers; ...; foreach my $timer (@timers_to_run) {...} }` over `method tick returns Maybe[Executor] { return $next unless @callbacks; ... return $next; }`
- cause: OTHER: NO-VOID / bare-return (the child's `return;` "returns nothing", which `returns` cannot say; the child also ends in a foreach)
- fix: WEAKENED: removed `returns` from both `tick`s (the parent's honest type cannot be kept without the child changing).
  Afterwards I tried REWRITTEN on a scratch copy: `return;` -> `return undef;` at 425 and 428 with both `returns Maybe[Executor]`
  compiles AND prints exactly the expected output (a sub ending in a foreach was accepted). So two tokens would have kept the
  annotation; I did not apply it because the brief prefers WEAKENED first and it changes list-context behaviour of `return`.
  Side finding: the override never returned `$next` as the parent does, so in a chain a ScheduledExecutor's tick gives undef
  and `run` recovers through `find_next_undone`. The type exposed that the override breaks the parent's contract (not a failing bug).

### 2. refaddr is a Maybe[Int]
- where: :181 and :184 (`Executor::set_next`)
- message: `$self_addr is Int, and this is a Maybe[Int]: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives Int (D368)`
- code: `my Int $self_addr = refaddr($self);`
- cause: OTHER: BUILTIN-MAYBE (`refaddr` of a non-reference is undef; for `$self` it never is)
- fix: FIXED-ANNOTATION: `my Maybe[Int] $self_addr`, `my Maybe[Int] $addr` (comparisons and `$seen{$addr}++` accept it). Message was clear.

### 3. typed variable in a `while (my T $x = shift @q)` gets the final undef
- where: :206 (`Executor::tick`)
- message (RUN time, not compile time): `fault: type: $f is CodeRef, and was given undef at examples/grey-executor.pl line 206.`
- code: `while (my CodeRef $f = shift @to_run) {`
- cause: MAYBE-NARROW (the assignment that ends the loop stores undef into the typed variable before the test fails; the doc's typed loop is only for `<STDIN>`)
- fix: FIXED-ANNOTATION: `while (my Maybe[CodeRef] $f = shift @to_run) {`; `$f->()` through a Maybe[CodeRef] is accepted. (`defined(my Maybe[T] $x = shift @q)` is documented but was not needed.)
  Surprising: the compiler accepted the wrong annotation and only the run found it; nothing warned at compile time.

### 4. a field set by a method is a Maybe, and a field is never narrowed
- where: :291 (`ScheduledExecutor::now`); field :271
- message: `what ScheduledExecutor->now returns is Num, and this is a Maybe[Num]: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives Num; no test narrows a field, which any method may write (D392): take it into a my of this block and test that (D368)`
- code: `field Maybe[Num] $time;  method now returns Num { $time = $clock; return $time; }`
- cause: FIELD-NARROW (the field has to be `Maybe[Num]` because it has no default, see 5; the assignment on the line before `return` does not narrow it)
- fix: FIXED-ANNOTATION: `now returns Maybe[Num]`, and the two callers `my Maybe[Num] $now` (:306, :395). Arithmetic on the Maybe is fine. The weakened type spreads to every caller.
  (a small perl program with the same field order shows `$time` is a number after construction, so the Maybe is the checker's lack of knowledge, not a real undef.)
  Alternative not taken: REWRITTEN `return $clock;` (a `my` copy as the message says).

### 5. a field set only in ADJUST
- where: :485 (`Promise::$status`); same shape at :271 (`$time`, confirmed by mutation), `Flow::Publisher::$executor` :789 and `Flow::Operation::$executor` :1222, `Flow::Publisher::Merge::$total_sources` :971
- message: `the field $status of Promise is Str, and has no default and no :param: it would be undef (D369)`
- code: `field Str $status;` ... `ADJUST { ...; $status = 'in progress'; }`
- cause: OTHER: ADJUST-INIT (a typed field must have a default or `:param`; ADJUST's assignment is not seen)
- fix: WEAKENED/FIXED-ANNOTATION: `field Maybe[Str] $status;` with `method status returns Maybe[Str]`. For `$time` (Maybe[Num], see 4). For the two `$executor` fields and Merge's `$total_sources` I left the field untyped (typing them Maybe made the typed fields they feed refuse, see 9).
  Not taken: REWRITTEN `field Str $status = 'in progress';`.

### 6. `my T $x;` declared, assigned on a later line, read in a closure
- where: :577 and :594 (`Promise::timeout`)
- message: `my Int $timer_id with nothing assigned to it: it would be undef, which an Int is not; give it a value, or declare it Maybe[Int] (D369)`
  after `my Maybe[Int] $timer_id;`: `the parameter $timer_id of ScheduledExecutor->cancel_scheduled is Int, and this is a Maybe[Int]: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives Int (D368)` (at :594:51, inside the closure)
- code: `my $timer_id; $timer_id = $scheduled_executor->schedule_delayed(...); ... sub ($value) { $scheduled_executor->cancel_scheduled($timer_id); ...}`
- cause: MAYBE-NARROW (a closure does not inherit narrowing, and a declaration split from its assignment cannot be an Int)
- fix: WEAKENED: left `my $timer_id;` untyped (tested at the Int parameter as it runs). A REWRITE would merge the declaration into the assignment 3 lines below, which moves lines.

### 7. a typed field refuses the untouchable test that tests the library's own guard
- where: :480 (`Promise::$executor`), triggered by the test at :2486
- message: `examples/grey-executor.pl:2486:48: the field $executor of Promise is Executor, and this is a Str (D368)`
- code: `field Executor $executor :param;` against the test `Promise->new(executor => "not an executor")` (the library's `ADJUST` throws a catchable Error when `$executor isa Executor` fails)
- cause: OTHER: GUARD-TEST (the program checks its own input by hand and a test deliberately feeds bad input; a typed place turns that catchable `die` into a compile refusal). Comment at :2480 shows the port had already dropped one such test because "the language faults on" it.
- fix: WEAKENED: `field $executor :param;` untyped; the hand check stays. This refusal is RIGHT (the value is a Str), and for this program it is a false positive, because the contract the program wants is "Error object thrown".

### 8. the same, found only at run time (an object of the wrong class)
- where: :570 (`Promise::timeout`) and :612 (`Promise::delay`), triggered by the test at :2844 (the `delay` test that follows, "rejects non-ScheduledExecutor: Invalid executor for delay", has the same shape; I weakened both together and did not see its own fault)
- message: `fault: type: the parameter $scheduled_executor of Promise->timeout is ScheduledExecutor, and was given an object of Executor at examples/grey-executor.pl line 2844.`
- code: `method timeout (Num $delay_ms, ScheduledExecutor $scheduled_executor)`; the tests give a plain Executor and expect `Error->throw` to be caught by try/catch (a type fault is not catchable, D13)
- cause: OTHER: GUARD-TEST (runtime variant; the test's variable has no type so nothing could be refused at compile time)
- fix: WEAKENED: `$scheduled_executor` untyped in both. Note the body already has `Error->throw(...) unless $scheduled_executor isa ScheduledExecutor;` and the compiler does not treat `Error->throw` as leaving, so the `isa` guard would not have narrowed an `Executor` parameter either.

### 9. a Maybe field handed to a typed field of another class
- where: :904 (ConcatSource), :990 (MergeSource), :992 (MergeSource); the same by analogy at the Zip site :1060, which I changed with no run
- message: `the field $downstream_subscription of Flow::Subscriber::ConcatSource is Flow::Subscription, and this is a Maybe[Flow::Subscription]: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives Flow::Subscription; no test narrows a field, which any method may write (D392): take it into a my of this block and test that (D368)`
  also `... the field $merge_subscription of Flow::Subscriber::MergeSource is Flow::Subscription, and this is a Maybe[...]` and `... the field $total_sources of Flow::Subscriber::MergeSource is Int, and this is a Maybe[Int]: ...`
- code: `$downstream_subscription = Flow::Subscription->new(...); ... Flow::Subscriber::ConcatSource->new(concat => $self, downstream_subscription => $downstream_subscription, ...)` with `field Maybe[Flow::Subscription] $downstream_subscription;`
- cause: FIELD-NARROW
- fix: WEAKENED: the SENDING fields (`$downstream_subscription` in Concat 878, Merge 972, Zip 1060; `$total_sources` in Merge 971) are untyped; the RECEIVING fields keep their class type, so the type check moves to the run (`new`'s pair).

### 10. a reference to a typed scalar, and no type for a scalar reference
- where: :991 (`Flow::Publisher::Merge::subscribe`), :1008
- message: `\$completed_count, which is Int: a reference to a typed variable would let it be written unchecked (D370); a closure over it is fine, and so is a copy`
- code: `field Int $completed_count = 0; ... completed_count_ref => \$completed_count`; the receiver does `${$completed_count_ref}++`
- cause: OTHER: NO-SCALARREF (a reference to a scalar is refused for a typed variable; there is no `ScalarRef[Int]`)
- fix: WEAKENED: `field $completed_count = 0;` untyped, and `$completed_count_ref` untyped. The message was clear and offered a way out that does not fit this code (shared mutable counter).

### 11. (positive) refusals and checks that worked
- :87 mutation `returns Int` for `(!!$f->($t))`: `what Predicate->test returns is Int, and this is a Bool: a Bool is no Str and no Int here (D366); say which it is to be, ? 1 : 0 (D368)`. `!!` and `eq` are Bool, as the annotations assumed.
- :288 mutation `field Int $clock`: `fault: type: $clock is Int, and was given a Num at ... line 296.`; :316 `my Int $end_time` faults likewise: the Int/Num annotations on `$clock`, `$end_time`, `$wait`, `$now` are live and hold.
- mutation of the Zip site: `my @publishers = @args;` untyped with `field ArrayRef[Flow::Publisher] $sources` gives `fault: type: the field $sources of Flow::Publisher::Zip is ArrayRef[Flow::Publisher], and was given an ArrayRef whose array has no type at ...`. So `ArrayRef[Flow::Publisher]` on the three `$sources` fields works only because I typed the slurpy `Flow::Publisher @publishers` (:1377, :1384) and the copy `my Flow::Publisher @publishers = @args` (:1394). All sibling tests pass with it.
- mutation `method collect_all returns ArrayRef` with `return @all;`: `Executor->collect_all returns ArrayRef, one value, and this is a list (D368): where a list is wanted perl gives back every value of it` (clear). Same for `pending_timers`. Not attempted otherwise, see 13.
- `CURLY_TYPE_CHECK_ALL=1` run of the final binary: same output, no `internal:` failure.

### 12. my annotation too narrow, found by a sibling program's tests
- where: :820 (`Flow::Publisher::unsubscribe`)
- message: `fault: type: the parameter $s of Flow::Publisher->unsubscribe is Flow::Subscription, and was given undef at examples/grey-flow-more.pl line 2141.` (in the smoke build, test "unsubscribe with undef is safe")
- code: `method unsubscribe (Flow::Subscription $s) { $subscription = undef; $executor->next_tick(sub { $s->on_unsubscribe }); }`
- cause: MY-MISTAKE (I annotated what the method uses, not what the tests call it with; nothing in this program's own tests reaches it)
- fix: FIXED-ANNOTATION: `Maybe[Flow::Subscription] $s`.

### 13. things I did not (or could not) type, no message (known, from the doc, one honest try on a scratch copy where noted)
- DUCK-TYPING: `Flow::Subscription::$publisher` :671 and `$subscriber` :672, `Flow::Publisher::subscribe ($subscriber)` :808 and `Flow` `$source` :1410. A subscriber is one of Flow::Subscriber, ConcatSource, MergeSource, ZipSource or Flow::Operation, and a publisher is Flow::Publisher (or a subclass) or Flow::Operation. They share no base class or role, and adding a role is not possible without adding lines.
- NO-UNION: `Flow->map($f)`/`grep($f)` take a code reference or a Function/Predicate (:1438, :1445); `Flow->to($subscriber)` takes a code reference, a Consumer or a Flow::Subscriber (:1420); `Flow::Publishers::zip`'s `$combiner` is a CodeRef or a BiFunction (:1393). `Promise::resolve ($_result)` and the `$result`/`$error` fields are any value.
- LIST-RETURN: `Executor::collect_all` :245 and `ScheduledExecutor::pending_timers` :394 return `@all` / `@pending` (scratch-copy message in 11). Left with no `returns`.
- NO-VOID: `Consumer::accept` :104, `BiConsumer::accept` :121, `Executor::next_tick` :198, `run` :229/:436, `ScheduledExecutor::wait` :295 and many Flow methods end in a `return;` or in a statement with no meant value. `returns` cannot say "nothing"; with `return;` the compiler refuses (scratch copy: `return; in Consumer->accept, which returns Bool: it gives undef where one value is wanted and nothing where a list is (T951); ...`), and for `run` a typed parent forces the child (`class ScheduledExecutor: the method run, its own, has no returns, and class Executor's run returns Int ...`). Left with no `returns`.
- CALLBACK TYPES (NO-FUNCTION-TYPE): the callbacks given to `Function`, `Predicate`, `Comparator`, `next_tick`, are only `CodeRef`; nothing says what they take or give. I put `returns Bool/Int` on the library's own closures (`sub ($t) returns Bool {...}`), and those are checked.
