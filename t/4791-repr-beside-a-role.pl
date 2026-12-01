# A class with a representation in a program that has a role (step 17c):
# composition keeps the representation (compose.ts rebuilds every class,
# and once dropped it); refereed by the translation under the roles perl
# (D334, D338).
use v5.42;
use experimental 'class';

role Named {
    method name () { return "named " . __CLASS__ }
}

class Person :does(Named) {
    field $age :param :reader;
}

class Pair :repr(ARRAY) {
    method first () { return $self->[0] }
    method name () { return "pair of " . scalar @$self }
}

my $p = Pair->new("x", "y");
say $p->first, " ", $p->name, " ", ref $p, " ", reftype($p);
say Person->new(age => 3)->name, " ", reftype(Person->new(age => 3));
say $p isa Pair ? 1 : 0, Person->new(age => 1) does Named ? 1 : 0;
