# LOG: grey-vector (Error, Tensor, Scalar, Vector, Matrix, and the program's subs)

Annotated lines 1-884 in place; `wc -l` stays 2394; the tests (886 on) are byte-identical to orig/.
`curlyc --erase` of the result equals orig/grey-vector.pl once blanks are ignored.
Final state: `./check.sh grey-vector` prints OK.
Check runs: 1 baseline on the untouched file, then 10 after annotating (R1..R9 below; R10 only confirms the final file).
Extra probe runs (8): a scratch copy in build/ with 60 extra calls appended, to reach library paths the
tests never run (the tests only call Vector->initialize and Matrix->new, and about 20 methods).
Probe output was held to perl 5.42's run of the original with the same calls.

Entries are in the order met. "R" is the check run that showed it.

## 1. R1: a Maybe[Num] reaching a Num
- where: examples/grey-vector.pl:219:37
- message: `what Tensor->sum returns is Num, and this is a Maybe[Num]: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives Num (D368)`
- code: `method sum returns Num { $self->reduce_data_array(\&main::ops_add, 0) }`, with `reduce_data_array(...) returns Maybe[Num]` (empty list and no initial gives undef)
- cause: MAYBE-NARROW (the `0` initial makes undef impossible; no type says so)
- fix: WEAKENED: dropped `returns Maybe[Num]` from reduce_data_array (line 109, its result is whatever the CodeRef gives anyway); sum, min_value, max_value keep their `returns` and are tested as they leave. The message's own remedy (`// 0`) would have been a REWRITTEN. Message was clear.

## 2. R2: a call on a subclass name returns the parent's type
- where: examples/grey-vector.pl:516:24 (and the same shape at 635 and 639, fixed with it, not reported separately)
- message: `what Vector->matrix_multiply returns is Vector, and this is a Tensor (D368)`
- code: `return Vector->initialize($p, \@result);` in `method matrix_multiply (Matrix $other) returns Vector`; Tensor's `sub initialize ... returns Tensor`
- cause: OTHER: SELF-TYPE (no type for "the class this was called on", so `Vector->initialize` is a Tensor). MESSAGE-UNCLEAR in part: it says "this is a Tensor" without saying that the call's type came from Tensor::initialize's `returns`.
- fix: WEAKENED: `returns Tensor` on Vector::matrix_multiply (494), Matrix::row_vector_at (634), Matrix::col_vector_at (638). The result is still tested as a Tensor.

## 3. R3: a one-index list slice is a list
- where: examples/grey-vector.pl:659:82
- message: `an anonymous sub returns Num, one value, and this is a list (D368): where a list is wanted perl gives back every value of it`
- code: `return ($self->slice_data_array( $x * $self->cols + ($y + $by) ))[0] if ...;` inside `sub (Int $x, Int $y) returns Num {` (shift_horz)
- cause: LIST-RETURN
- fix: WEAKENED: dropped `returns Num` on that anonymous sub (658). The six other anonymous subs with `returns Num` were accepted.

## 4. R4: a field typed ArrayRef[Int] given an untyped [ ... ] (runtime)
- where: examples/grey-vector.pl:43 (the field), raised from the `new` at 144
- message: `fault: type: the field $shape of Tensor is ArrayRef[Int], and was given an ArrayRef whose array has no type at examples/grey-vector.pl line 43.`
- code: `field ArrayRef[Int] $shape :param :reader;` with `return $class->new( shape => [ ref $shape ? $shape->@* : $shape ], data => $initial )`
- cause: TYPED-PLACE (the class is `$class`, found at run time, so the `[ ... ]` is made with no type; INVARIANT behind it). MESSAGE-UNCLEAR: for a field the line named is the field's declaration, not the `new` that passed the array (a parameter's fault names the call). Every test died at the first `Vector->initialize`.
- fix: WEAKENED: `field ArrayRef $shape`. I also tried the doc's remedy in a scratch run (R8): `my ArrayRef[Int] $s = [ ... ]; return $class->new(shape => $s, ...)` on one line. The tests passed with it. A probe then faulted in `Scalar->initialize(5)` (its `([1], $args[0])` also reaches `new` untyped), which no test calls. Reverted; so the REWRITTEN fix needs a change at every site that reaches `new`, and the tests did not show the second one.

## 5. R5 went OK, but a probe found the same thing in an untested path
- where: examples/grey-vector.pl:147 (found by probe, line 656 of the scratch file calling `$m->shift_horz(1)`)
- message: `fault: type: the parameter $shape of Tensor->construct is ArrayRef[Int], and was given an ArrayRef whose array has no type at probe.pl line 656.`
- code: `sub construct (Str $class, ArrayRef[Int] $shape, CodeRef $f)` called as `__CLASS__->construct( [ $self->shape->@* ], sub ...)` (shift_horz 656, copy_row 673, binary_op 769)
- cause: TYPED-PLACE (`__CLASS__->`: the class, so the parameter, is found at run time)
- fix: WEAKENED: `ArrayRef $shape`. NOTE: the annotation passed `./check.sh` (R5: OK). The three callers (shift_horz, copy_row, Matrix::binary_op with a Vector) are not run by the tests. Only the probe showed it; the compiler did not.

## 6. Tried on purpose (R7): one type for "Vector or Matrix"
- where: examples/grey-vector.pl:741:29 (Matrix::matrix_multiply)
- message: `->cols: Tensor has no method cols, and this is a Tensor by its type (D384); Matrix has one: a variable with no type calls whatever its object has`
- code: `method matrix_multiply (Tensor $other)` then `my Int $p = $other->cols;` after `if ($other isa Vector) { ...; return ...; }`
- cause: DUCK-TYPING (with NO-UNION: the parameter is a Vector or a Matrix, and the common type has no `cols`; the negation of `isa Vector` narrows nothing)
- fix: WEAKENED: `$other` left untyped (the method keeps `returns Tensor`). Message was clear and named the way out.

## 7. NO-UNION, met before any run (no message)
- where: 25 `$other` parameters (add/sub/mul/div/mod/pow, eq..cmp, and/or, min/max, the four *_inplace, zip_data_arrays, binary_op x2, Matrix::matrix_multiply); the `$shape` of initialize, ones, zeros, sequence, random, randn, tensor_calculate_size and _strides, tensor_allocate_data_array; `$initial` of initialize; field `$data` (line 42)
- code: `method add ($other) returns Tensor { $self->binary_op(\&main::ops_add, $other) }`: `$other` is a Tensor, a Scalar or a plain number; `Vector->initialize(3, [..])` takes `$shape` as 3 or [3]; `data => 1` or `data => [..]` or a Scalar
- cause: NO-UNION
- fix: WEAKENED: all left untyped. Field `$data` could not take even `ArrayRef`: `ones` and `zeros` pass a number, so it would fault at once (reasoned from the code, not run).

## 8. NO-FUNCTION-TYPE (no message)
- where: every `CodeRef $f` (map_data_array 90, zip_data_arrays 97, reduce_data_array 109, unary_op 229, binary_op 233 and 767, construct 147)
- code: `method map_data_array (CodeRef $f) returns ArrayRef[Num] { ...; [ map { $f->($_) } @items ] }`
- cause: NO-FUNCTION-TYPE: `CodeRef` says nothing of arity or result; what `$f->(...)` gives is Any, tested where it is stored (here, into the `ArrayRef[Num]`)
- fix: WEAKENED: plain `CodeRef`.

## 9. LIST-RETURN, met before any run (no message)
- where: to_list (70), slice_data_array (80), dim_index (129), dim_at (213), row_indices (607), col_indices (612), row_at (621), col_at (622), tensor_calculate_strides (800, a list, or the scalar `$shape` for a non-reference)
- code: `method to_list { return $data->@* }`
- cause: LIST-RETURN
- fix: WEAKENED: no `returns`; their parameters are typed. Their list values are tested where stored (`my Int @strides = ...`, `Int @indices`).

## 10. Surprise for the better: nothing refused in the common paths
- where: whole library
- code: `field Int @strides :reader;` read by `main::tensor_indicies_to_flat(\@indicies, \@strides)` with `(ArrayRef[Int] $indicies, ArrayRef[Int] $strides)`; `my Maybe[Int] $step = pop @to_draw;` tested with `if (defined $step)`; `$other isa Vector` untyped; `for (my Int $i ...)` C-style loops; `my (Int $rows, Int $cols) = $shape->@*;`; typed anonymous sub parameters `sub (Num $n) returns Num`; `Str %opts` slurpy hash
- message: none (OK)
- cause: OTHER: worked as written. The exact stamp of `\@indicies` (a typed slurpy array) and `\@strides` (a typed field array) met `ArrayRef[Int]` with no work, and `defined` narrowing did what a reader would write.
- fix: none needed.

## Probes (not in the file; each is a call the tests do not make)
Same program with the same calls, run by perl 5.42 as the oracle. Those that a type stopped:

### P1. Numeric strings from an untyped caller
- where: probe calls `$v->add("3")` (fault raised in ops_add, examples line 838) and `$v->index_of("5")` (Vector::index_of, line 472)
- message: `fault: type: the parameter $m of ops_add is Num, and was given a Str at probe.pl line 101.` and `fault: type: the parameter $value of Vector->index_of is Num, and was given a Str at probe.pl line 2456.`
- code: `sub ops_add (Num $n, Num $m) returns Num { $n + $m }` called from `zip_data_arrays` with a caller's `"3"`; perl prints Vector 14,16
- cause: STR-FROM-TEXT (a number read from input is a Str)
- fix: none: the annotation is the contract, kept (this is the language's rule that "42" is no Int). Weakening would be `Str $m`, which checks nothing. Same with data `["3","4"]` in a Vector.

### P2. A fraction as an index (right refusal)
- message: `fault: type: an element of an Int array was given a Num at probe.pl line 2443.`
- code: `$v->at(0.5)`, `method at (Int @coords)`; perl truncates silently to element 0
- cause: INT-NUM (correct)
- fix: none; the annotation caught a real mismatch.

### P3. Wrong class given (right refusal, but not catchable)
- message: `fault: type: the parameter $other of Vector->dot_product is Vector, and was given an object of Scalar at probe.pl line 2456.`
- code: `$v->dot_product(Scalar->initialize(1))`; perl dies with "The number of indicies must match the rank got(1) expected(0)", which try/catch or `throws_ok` would catch
- cause: OTHER: a type fault is a stop, not a die; a program that relied on catching a bad-argument die changes behaviour
- fix: none. Same for `Tensor->new(shape => $three)` (fault `the field $shape of Tensor is ArrayRef, and was given an Int`; perl: die `Can't use string ("3") as an ARRAY ref`), and a literal `Tensor->new(shape => 3, ...)` is refused at compile time: `probe.pl:2463:59: the field $shape of Tensor is ArrayRef, and this is an Int (D368)`.

All other probes (shift_horz, copy_row, transpose, both matrix_multiply, concat, stack, eye, diagonal, square, row/col_vector_at, ones, zeros, sequence, construct on rank 2 and 3, random, randn, Scalar, sigmoid, relu, tanh, softmax, mean, clamp, the four in-place ops, DUMP, to_string of each class, min_value of an empty vector, mod, pow, not, round_down, round_up, fract, Vector->concat, Vector x Matrix, Matrix.eq(Vector), Error->throw) print what perl prints, after fixes 4 and 5.

## Not found
No annotation exposed a value of the wrong kind in the library or the tests: every refusal or fault above was my annotation's, or a language limit. Library oddities that no type can see (not caused by the annotations): Matrix::concat and stack print `$m1->rows` twice (556) and `$m1->cols` twice (568) in their die messages; ops_fract returns int(n) - n, which is -0.5 for 5.5.
