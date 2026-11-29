# grey-static's Option and Result, from stevan/grey-static (a2f7ad5),
# lib/grey/static/datatypes/util/, with the four constructors its loader
# exports (Some, None, Ok, Error) and its tests,
# t/grey/static/05-datatypes/300-util/, as a program that prints what each
# test checked, then each method once more on both variants. The classes
# are as written but for the bends (D8), each marked "bend:" and recorded
# in examples/BENDS.md.
use v5.42;
use experimental 'class';

class Option {
    # bend: use overload '""' => \&to_string (overloading is cut)

    field $some :param = undef;

    method defined {  defined($some) }
    method empty   { !defined($some) }

    method get { $some // die 'Runtime Error: calling get on None' }

    method get_or_else ($f) { $some // (ref $f eq 'CODE' ? $f->() : $f) }
    method or_else     ($f) { Option->new(some => $some) // (ref $f eq 'CODE' ? $f->() : $f) }

    method map ($f) { defined $some ? Option->new(some => $f->($some)) : Option->new }

    method to_string {
        return defined $some
            ? sprintf 'Some(%s)' => $some
            : 'None()';
    }
}

class Result {
    field $ok    :param :reader = undef;
    field $error :param :reader = undef;

    method failure { defined $error }
    method success { defined $ok    }

    method get_or_else ($f) { $ok // (ref $f eq 'CODE' ? $f->() : $f) }
    method or_else     ($f) { defined $ok ? Result->new(ok => $ok) : (ref $f eq 'CODE' ? $f->() : $f) }

    method map ($f) { defined $ok ? Result->new(ok => $f->($ok)) : Result->new(error => $error) }

    method to_string {
        return defined $ok
            ? sprintf 'Ok(%s)'    => $ok
            : sprintf 'Error(%s)' => $error;
    }
}

# bend: export_lexically('&None' => sub () { ... }, ...), the loader's (step 18)
sub None ()        { Option->new }
sub Some ($value)  { Option->new(some  => $value) }
sub Ok ($value)    { Result->new(ok    => $value) }
sub Error ($error) { Result->new(error => $error) }

sub ok ($test, $name) { say $test ? "ok" : "not ok", " - $name" }
sub is ($got, $want, $name) { say $got eq $want ? "ok" : "not ok", " - $name: $got" }
sub isa_ok ($x, $class) { say ref($x) eq $class ? "ok" : "not ok", " - isa $class" }

say "# 001-option.t";
my $x = Some(100);
isa_ok($x, 'Option');
ok($x->defined, '... x is defined');
ok(!$x->empty, '... x is not empty');
is($x->get, 100, '... got the value from x');
is($x->get_or_else(200), 100, '... got the value from x');
my $x2 = $x->or_else(200);
isa_ok($x2, 'Option');
ok($x2->defined, '... x2 is defined');
ok(!$x2->empty, '... x2 is not empty');
is($x2->get, 100, '... got the value from x2 (which is x)');
my $y = None();
isa_ok($y, 'Option');
ok(!$y->defined, '... y is not defined');
ok($y->empty, '... y is empty');
is($y->get_or_else(200), 200, '... got the get_or_else value from y');

say "# 002-result.t";
sub divide ($x, $y) {
    return Error('Cannot divide by zero') if $y == 0;
    return Ok( $x / $y );
}
my $r1 = divide(1, 0);
isa_ok($r1, 'Result');
ok($r1->failure, '... r1 it was a failure');
ok(!$r1->success, '... r1 it was not a success');
my $r2 = $r1->or_else(Ok(0));
isa_ok($r2, 'Result');
ok(!$r2->failure, '... r2 it was not a failure');
ok($r2->success, '... r2 it was a success');
my $r3 = divide(1, 2)->map(sub ($x) { $x * 10 });
isa_ok($r3, 'Result');
ok(!$r3->failure, '... r3 it was not a failure');
ok($r3->success, '... r3 it was a success');
is($r3->ok, 5, '... r3 got the mapped value');

say "# each method on both variants";
for my $o (Some(21), None()) {
    say $o->to_string, ": map ", $o->map(sub ($v) { $v * 2 })->to_string,
        ", get_or_else ", $o->get_or_else(sub { "computed" }),
        # None's or_else gives None: Option->new(...) is an object, always defined
        ", or_else ", $o->or_else(Some(5))->to_string;
}
for my $r (divide(10, 4), divide(1, 0)) {
    say $r->to_string, ": map ", $r->map(sub ($v) { $v + 1 })->to_string,
        ", get_or_else ", $r->get_or_else(sub { -1 }),
        ", or_else ", $r->or_else(sub { Ok("recovered") })->to_string,
        ", error ", $r->error // "none";
}
say Some(0)->defined ? "Some(0) is defined" : "Some(0) is not defined";
say Some(undef)->empty ? "Some(undef) is empty" : "Some(undef) is not empty";
try { None()->get } catch ($e) { print "caught: $e" }
