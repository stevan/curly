use v5.42;
use experimental 'class';
role Tagged {
    field $tag :param = "t";
    ADJUST { $tag = uc $tag }
    method tag () { $tag }
}
class Base :repr(ARRAY) {
    ADJUST { push @$self, "a1" }
    my method twice ($x) { return $x . $x }
    method show () { return join ",", map { $self->&twice($_) } @$self }
    ADJUST { push @$self, "a2" }
    sub build ($class, @x) { return $class->new(@x) }
}
class Leaf :isa(Base) {
    ADJUST { unshift @$self, "leaf" }
}
class Thing :does(Tagged) { }
say Leaf->build("x")->show;
say Base->build->show;
say Thing->new(tag => "q")->tag;
