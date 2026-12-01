# Instances with a representation among the rest (step 17c): held in a
# field of a class as perl 5.42 has it; a `my method` and `->&` in one; a
# method with no body gives nothing back (T836); an empty method of each
# shape; isa across the kinds.
use v5.42;
use experimental 'class';

class Point :repr(ARRAY) {
    my method at ($i) { return $self->[$i] }
    method x () { return $self->&at(0) }
    method y () { return $self->&at(1) }
    method hook () { }
    method show () { return "(" . $self->x . ", " . $self->y . ")" }
}

class Shape {
    field $name :param :reader;
    field $points :param;
    method describe () { return "$name: " . join(" ", map { $_->show } @$points) }
}

my $line = Shape->new(name => "line", points => [Point->new(0, 0), Point->new(3, 4)]);
say $line->describe;
my @got = Point->new(1, 2)->hook;
my $one = Point->new(1, 2)->hook;
say scalar(@got), " ", defined $one ? "defined" : "undef";
my $p = Point->new(5, 6);
say $p isa Point ? "Point" : "no", " ", $p isa Shape ? "Shape" : "no", " ", $line isa Point ? "Point" : "no";
say reftype($line), " ", reftype($p);
