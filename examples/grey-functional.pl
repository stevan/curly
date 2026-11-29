# grey-static's functional classes: seven classes, each round a code
# reference, from stevan/grey-static (a2f7ad5), lib/grey/static/functional/,
# with their tests, t/grey/static/01-functional/, as a program that prints
# what each test compared. The classes are as written but for the bends
# (D8), each marked "bend:" and recorded in examples/BENDS.md: the Error
# class is the port's own, and Comparator's two singletons are variables
# of the file, for want of state.
use v5.42;
use experimental 'class';

# bend: grey::static::error's Error class is not ported (Stevan: not
# wanted); the port's own has the one class method the classes call
class Error {
    sub throw ($class, %opts) { die "$opts{message}: $opts{hint}\n" }
}

class Supplier {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Supplier",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method get { return $f->(); }
}

class Function {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Function",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method apply ($t) { return $f->($t); }

    method curry    ($t) { Supplier ->new( f => sub      { return $f->($t) } ) }
    method compose  ($g) { __CLASS__->new( f => sub ($t) { return $f->($g->apply($t)) } ) }
    method and_then ($g) { __CLASS__->new( f => sub ($t) { return $g->apply($f->($t)) } ) }
}

class BiFunction {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for BiFunction",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method apply ($t, $u) { return $f->($t, $u); }

    method curry    ($t) { Function ->new( f => sub ($u)     { return $f->($t, $u) } ) }
    method rcurry   ($u) { Function ->new( f => sub ($t)     { return $f->($t, $u) } ) }
    method and_then ($g) { __CLASS__->new( f => sub ($t, $u) { return $g->apply($f->($t, $u)) } ) }
}

class Predicate {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Predicate",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method test ($t) { return (!!$f->($t)); }

    method not      { __CLASS__->new( f => sub ($t) { return !(!!$f->($t)) } ) }
    method and ($p) { __CLASS__->new( f => sub ($t) { return (!!$f->($t)) && (!!$p->test($t)) } ) }
    method or  ($p) { __CLASS__->new( f => sub ($t) { return (!!$f->($t)) || (!!$p->test($t)) } ) }
}

class Consumer {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Consumer",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method accept($t) { $f->($t); return }

    method and_then ($g) {
        __CLASS__->new( f => sub ($t) { $f->($t); $g->accept($t); return } )
    }
}

class BiConsumer {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for BiConsumer",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method accept($t, $u) { $f->($t, $u); return }

    method and_then ($g) {
        __CLASS__->new( f => sub ($t, $u) { $f->($t, $u); $g->accept($t, $u); return } )
    }
}

my ($numeric_singleton, $alpha_singleton);

class Comparator {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Comparator",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method compare ($l, $r) { return $f->($l, $r) }

    method reversed {
        __CLASS__->new( f => sub ($l, $r) {
            my $result = $f->($l, $r);
            return -1 if $result > 0;
            return  1 if $result < 0;
            return 0;
        })
    }

    # bend: state $singleton = $class->new(...) (state, D160): a variable of
    # the file, above the class
    sub numeric ($class) {
        $numeric_singleton = $class->new( f => sub ($l, $r) { $l <=> $r } ) unless defined $numeric_singleton;
        return $numeric_singleton;
    }

    sub alpha ($class) {
        $alpha_singleton = $class->new( f => sub ($l, $r) { $l cmp $r } ) unless defined $alpha_singleton;
        return $alpha_singleton;
    }
}

# ---- the tests: each prints what its eq_or_diff compared, and its isa_ok

my @got;
sub isa_ok ($x, $class) { say "  isa $class: ", ref($x) eq $class ? "ok" : "NOT OK" }
sub got ($name) { say "$name: ", join(",", map { $_ eq "" ? "''" : $_ } @got); @got = (); }

{   # 001-bi-function.t
    my $b1 = BiFunction->new( f => sub ($t, $u) { "$t$u" });
    isa_ok($b1, 'BiFunction');
    push @got => $b1->apply(5, 10);
    my $b2 = $b1->curry(10);
    isa_ok($b2, 'Function');
    push @got => $b2->apply(12);
    my $b3 = $b1->rcurry(10);
    isa_ok($b3, 'Function');
    push @got => $b3->apply(5);
    my $b4 = $b2->curry(20);
    isa_ok($b4, 'Supplier');
    push @got => $b4->get;
    my $b5 = $b1->and_then(Function->new( f => sub ($x) { "THEN($x)" }));
    isa_ok($b5, 'BiFunction');
    push @got => $b5->apply(100, 200);
    got('001-bi-function');
}

{   # 002-comparator.t
    my $c1 = Comparator->new( f => sub ($l, $r) { $l <=> $r } );
    isa_ok($c1, 'Comparator');
    push @got => $c1->compare(2, 3), $c1->compare(2, 2), $c1->compare(2, 1);
    my $c2 = $c1->reversed;
    isa_ok($c2, 'Comparator');
    push @got => $c2->compare(2, 3), $c2->compare(2, 2), $c2->compare(2, 1);
    my $c3 = Comparator->numeric;
    isa_ok($c3, 'Comparator');
    push @got => $c3->compare(2, 3), $c3->compare(2, 2), $c3->compare(2, 1);
    my $c4 = Comparator->alpha;
    isa_ok($c4, 'Comparator');
    push @got => $c4->compare('a', 'b'), $c4->compare('a', 'a'), $c4->compare('b', 'a');
    my $c5 = $c4->reversed;
    isa_ok($c5, 'Comparator');
    push @got => $c5->compare('a', 'b'), $c5->compare('a', 'a'), $c5->compare('b', 'a');
    say "  singleton: ", Comparator->numeric == $c3 ? "same" : "new";
    got('002-comparator');
}

{   # 003-consumer.t; bend: my sub capture, and \&capture (my sub, D160)
    my $capture = sub ($x) { push @got => $x };
    my $c1 = Consumer->new( f => $capture );
    my $c2 = $c1->and_then(Consumer->new( f => $capture ));
    $c2->accept(10);
    got('003-consumer');
}

{   # 004-function.t
    my $f1 = Function->new( f => sub ($t) { push @got => $t; return $t });
    isa_ok($f1, 'Function');
    $f1->apply(5);
    my $f2 = $f1->curry(10);
    isa_ok($f2, 'Supplier');
    $f2->get;
    my $f3 = $f1->and_then(Function->new( f => sub ($x) { push @got => "THEN($x)" }));
    isa_ok($f3, 'Function');
    $f3->apply(100);
    my $f4 = $f1->compose(Function->new( f => sub ($x) { push @got => $x; $x + 10 }));
    isa_ok($f4, 'Function');
    $f4->apply(100);
    got('004-function');
}

{   # 005-predicate.t
    my $p1 = Predicate->new( f => sub ($x) { $x > 5 } );
    isa_ok($p1, 'Predicate');
    push @got => $p1->test(10), $p1->test(3);
    my $p2 = $p1->not;
    isa_ok($p2, 'Predicate');
    push @got => $p2->test(10), $p2->test(3);
    my $p3 = Predicate->new( f => sub ($x) { $x < 20 } );
    my $p4 = $p1->and($p3);
    isa_ok($p4, 'Predicate');
    push @got => $p4->test(10), $p4->test(3), $p4->test(25);
    my $p5 = Predicate->new( f => sub ($x) { $x == 3 } );
    my $p6 = $p1->or($p5);
    isa_ok($p6, 'Predicate');
    push @got => $p6->test(10), $p6->test(3), $p6->test(4);
    got('005-predicate');
}

{   # 006-supplier.t; bend: sub { state $i = 10; $i++ } (state, D160)
    my $i = 10;
    my $s1 = Supplier->new( f => sub { $i++ } );
    isa_ok($s1, 'Supplier');
    push @got => $s1->get, $s1->get, $s1->get;
    got('006-supplier');
}

{   # 007-bi-consumer.t
    my $capture = sub ($x, $y) { push @got => $x, $y };
    my $c1 = BiConsumer->new( f => $capture );
    isa_ok($c1, 'BiConsumer');
    $c1->accept(10, 20);
    my $c2 = $c1->and_then(BiConsumer->new( f => $capture ));
    isa_ok($c2, 'BiConsumer');
    $c2->accept(10, 20);
    got('007-bi-consumer');
}

{   # 008-predicate-combinations.t
    my $greater_than_5 = Predicate->new( f => sub ($x) { $x > 5 } );
    my $less_than_20   = Predicate->new( f => sub ($x) { $x < 20 } );
    my $equals_3       = Predicate->new( f => sub ($x) { $x == 3 } );
    my $between_5_and_20 = $greater_than_5->and($less_than_20);
    isa_ok($between_5_and_20, 'Predicate');
    push @got => $between_5_and_20->test(3), $between_5_and_20->test(10), $between_5_and_20->test(25);
    my $between_or_3 = $between_5_and_20->or($equals_3);
    isa_ok($between_or_3, 'Predicate');
    push @got => $between_or_3->test(3), $between_or_3->test(10), $between_or_3->test(25);
    my $not_between = $between_5_and_20->not;
    isa_ok($not_between, 'Predicate');
    push @got => $not_between->test(3);
    my $greater_than_10 = Predicate->new( f => sub ($x) { $x > 10 } );
    my $less_than_5     = Predicate->new( f => sub ($x) { $x < 5 } );
    my $inside_range    = $greater_than_10->or($less_than_5)->not;
    isa_ok($inside_range, 'Predicate');
    push @got => $inside_range->test(7);
    got('008-predicate-combinations');
}

{   # 009-function-composition.t
    my $add_10 = Function->new( f => sub ($x) { $x + 10 } );
    my $mul_2  = Function->new( f => sub ($x) { $x * 2 } );
    my $div_2  = Function->new( f => sub ($x) { $x / 2 } );
    push @got => $add_10->apply(5);
    my $double_then_add = $add_10->compose($mul_2);
    isa_ok($double_then_add, 'Function');
    push @got => $double_then_add->apply(10);
    my $add_then_double = $add_10->and_then($mul_2);
    isa_ok($add_then_double, 'Function');
    push @got => $add_then_double->apply(5);
    my $complex = $div_2->and_then($add_10)->and_then($mul_2);
    isa_ok($complex, 'Function');
    push @got => $complex->apply(20);
    push @got => $mul_2->compose($add_10)->apply(5), $add_10->and_then($mul_2)->apply(5);
    got('009-function-composition');
}

{   # 010-consumer-chaining.t
    my $c1 = Consumer->new( f => sub ($x) { push @got => "log:$x" } );
    my $c2 = Consumer->new( f => sub ($x) { push @got => "validate:$x" } );
    my $c3 = Consumer->new( f => sub ($x) { push @got => "process:$x" } );
    my $pipeline = $c1->and_then($c2)->and_then($c3);
    isa_ok($pipeline, 'Consumer');
    $pipeline->accept(10);
    my $bc1 = BiConsumer->new( f => sub ($x, $y) { push @got => "log:$x;$y" } );
    my $bc2 = BiConsumer->new( f => sub ($x, $y) { push @got => "sum:$x;$y" } );
    my $bc3 = BiConsumer->new( f => sub ($x, $y) { push @got => "product:$x;$y" } );
    my $bi_pipeline = $bc1->and_then($bc2)->and_then($bc3);
    isa_ok($bi_pipeline, 'BiConsumer');
    $bi_pipeline->accept(5, 15);
    got('010-consumer-chaining');
}

{   # 011-currying-chains.t; bend: sub ($a, $b) (D55)
    my $concat = BiFunction->new( f => sub ($x, $y) { "$x$y" } );
    isa_ok($concat, 'BiFunction');
    push @got => $concat->apply('A', 'B');
    my $concat_A = $concat->curry('A');
    isa_ok($concat_A, 'Function');
    push @got => $concat_A->apply('1'), $concat_A->apply('2');
    my $concat_Y = $concat->rcurry('Y');
    isa_ok($concat_Y, 'Function');
    push @got => $concat_Y->apply('X');
    my $concat_XY = $concat->curry('X')->curry('Y');
    isa_ok($concat_XY, 'Supplier');
    push @got => $concat_XY->get, $concat_XY->get;
    got('011-currying-chains');
}

{   # 012-common-patterns.t
    my $identity = Function->new( f => sub ($x) { $x } );
    isa_ok($identity, 'Function');
    push @got => $identity->apply(42), $identity->apply('hello');
    my $constant_100 = Function->new( f => sub ($x) { 100 } );
    push @got => $constant_100->apply(1), $constant_100->apply(999);
    my $always_true = Predicate->new( f => sub ($x) { true } );
    push @got => $always_true->test(0), $always_true->test(undef);
    my $always_false = Predicate->new( f => sub ($x) { false } );
    push @got => $always_false->test(1), $always_false->test('anything');
    push @got => $identity->and_then(Function->new( f => sub ($x) { $x + 5 } ))->apply(0);
    got('012-common-patterns');
}

# 050-validation.t: each class takes a code reference and nothing else
for my $bad ("not a coderef", [], {}, 123) {
    try { Function->new(f => $bad); say "accepted" }
    catch ($e) { print "Function: $e" }
}
try { Predicate->new(f => []) }               catch ($e) { print "Predicate: $e" }
try { Consumer->new(f => {}) }                catch ($e) { print "Consumer: $e" }
try { BiFunction->new(f => 123) }             catch ($e) { print "BiFunction: $e" }
try { BiConsumer->new(f => "x") }             catch ($e) { print "BiConsumer: $e" }
try { Supplier->new(f => undef) }             catch ($e) { print "Supplier: $e" }
try { Comparator->new(f => [1]) }             catch ($e) { print "Comparator: $e" }
say "sorted: ", join " ", sort { Comparator->numeric->reversed->compare($a, $b) } 3, 10, 1, 7, 2;
