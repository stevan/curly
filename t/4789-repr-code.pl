# A CODE representation (step 17c; D340, D341, T830, T837): the instance
# holds the code given, which is never blessed itself, and a call through
# the instance is a call of that code, so __SUB__ in it is the code given;
# an instance made of an instance holds the innermost code.
use v5.42;
use experimental 'class';

class Supplier :repr(CODE) {
    method get () { return $self->() }
}

class Function :repr(CODE) {
    method apply ($x) { return $self->($x) }
    method and_then ($g) {
        my $f = $self;
        return Function->new(sub ($x) { $g->apply($f->apply($x)) });
    }
}

my $f;
$f = sub { return ref(__SUB__) . " " . (__SUB__ == $f ? "f" : "not f") };
my $s = Supplier->new($f);
my $t = Supplier->new($s);
say $f->();
say $s->();
say $s->get;
say $t->get;
say ref $f, " ", ref $s, " ", ref $t, " ", $s == $f ? "same" : "diff";

my $double = Function->new(sub ($x) { $x * 2 });
my $inc = Function->new(sub ($x) { $x + 1 });
say $double->apply(5), " ", $inc->apply(5), " ", $double->and_then($inc)->apply(5), " ", $inc->and_then($double)->apply(5);

my $count = 0;
my $counter = Supplier->new(sub { return ++$count });
$counter->get for 1 .. 3;
my $now = $counter->();
say $count, " ", $now, " ", reftype($counter);

my $fact;
$fact = Function->new(sub ($n) { $n <= 1 ? 1 : $n * __SUB__->($n - 1) });
say $fact->apply(10);
