# A SCALAR representation (step 17c; D339, D340, T835): `new` copies its
# one value; a method changes the instance's own scalar; reftype is REF
# while it holds a reference; an instance thrown with die and caught.
use v5.42;
use experimental 'class';

class Counter :repr(SCALAR) {
    method inc ($by = 1) { $$self += $by; return $$self }
    method value () { return $$self }
}

class Box :repr(SCALAR) {
    method get () { return $$self }
    method put ($v) { $$self = $v; return $self }
}

class Failure :repr(SCALAR) {
    method message () { return "failed: $$self" }
}

my $start = 10;
my $c = Counter->new($start);
$c->inc;
$c->inc(5);
say $c->value, " ", $start;
my $d = Counter->new(0);
say $d->inc, " ", $c->value;

my $box = Box->new([1, 2, 3]);
say reftype($box), " ", scalar @{ $box->get };
$box->put(7);
say reftype($box), " ", $box->get, " ", ref $box;
say Box->new(undef)->get // "undef";

for my $n (1, 2) {
    try {
        die Failure->new("step $n") if $n == 2;
        say "step $n fine";
    } catch ($e) {
        say ref $e, ": ", $e->message;
        say $e isa Failure ? "a Failure" : "something else";
    }
}
