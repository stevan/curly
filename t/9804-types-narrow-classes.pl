# isa and does narrow to what is under the variable's type, and a Maybe of an object is defined where it is true (D393, D384).
use v5.42;
use experimental "class";
role Named { method name; }
role Loud :does(Named) { method shout() returns Str { return uc($self->name); } }
class Shape {
    method name() returns Str { return "shape"; }
    method area() returns Int { return 1; }
}
class Square :isa(Shape) :does(Loud) {
    method name() returns Str { return "square"; }
    method side() returns Int { return 2; }
}
class Plain :does(Named) {
    method name() returns Str { return "plain"; }
}
sub describe(Shape $s) returns Str {
    if ($s isa Square) { return "side " . $s->side . " area " . $s->area; }
    return "area " . $s->area;
}
sub loud(Named $n) returns Str {
    return $n->shout if $n does Loud;
    return $n->name;
}
sub maybe(Maybe[Shape] $s) returns Str {
    if ($s) { my Shape $got = $s; return $got->name; }
    return $s isa Square ? "never" : "nothing";
}
sub side_of(Maybe[Shape] $s) returns Int {
    return $s->side if $s isa Square;
    return 0;
}
say describe(Square->new), " / ", describe(Shape->new), " / ", loud(Square->new), " ", loud(Plain->new);
say maybe(Shape->new), " ", maybe(undef), " ", side_of(Square->new), side_of(Shape->new), side_of(undef);
