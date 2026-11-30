# Class methods (D323): a sub in a class's block, called on a class's name,
# on __CLASS__ in a method, or on a class method's first parameter; that
# parameter is the class's name, a string.
use v5.42;
use experimental 'class';

class Shape {
    field $name :param :reader;
    field $sides :param :reader = 0;

    sub named ($class, $name) { return $class->new(name => $name) }
    sub kind ($class) { return "a shape" }
    sub describe ($class) { return "$class is " . $class->kind }
    sub counts ($class, @n) { return map { $_ * 2 } @n }
    sub nothing { }
    sub depth ($class, $n) { return $n <= 0 ? 0 : 1 + $class->depth($n - 1) }
    sub maker ($class) { return sub ($n) { $class->new(name => $n) } }
    method again { return __CLASS__->named($name . "'") }
    method family { return __CLASS__->kind }
}

class Square :isa(Shape) {
    sub kind ($class) { return "a square" }
    sub of_side ($class, $n) { return $class->new(name => "side $n", sides => 4) }
}

say Shape->named("blob")->name, " ", ref Shape->named("blob");
say ref Square->named("sq"), " ", Square->named("sq")->name;
say Shape->describe;
say Square->describe;
say Square->new(name => "x")->family, " ", Shape->new(name => "y")->family;
say ref Square->new(name => "x")->again, " ", Square->new(name => "x")->again->name;
my @c = Shape->counts(1, 2, 3);
say "@c";
my @none = Shape->nothing;
say scalar(@none), " ", defined(Shape->nothing) ? "defined" : "undef";
say Square->depth(4);
my $make = Square->maker;
say ref $make->("made"), " ", $make->("made")->name;
say Square->of_side(3)->sides, " ", ref Square->of_side(3);
