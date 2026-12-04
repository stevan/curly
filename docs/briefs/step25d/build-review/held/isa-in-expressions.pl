use v5.42;
use experimental "class";
role Named { method name; }
role Loud :does(Named) { method shout() returns Str { return uc($self->name); } }
class Shape { method name() returns Str { return "shape"; } method area() returns Int { return 1; } }
class Square :isa(Shape) :does(Loud) { method name() returns Str { return "square"; } method side() returns Int { return 2; } }
class Tiny :isa(Square) { method side() returns Int { return 1; } method wee() returns Int { return 9; } }
class Circle :isa(Shape) { method name() returns Str { return "circle"; } method r() returns Int { return 3; } }
class Plain :does(Named) { method name() returns Str { return "plain"; } }

sub f(Maybe[Shape] $s) {
    my $t = $s isa Square ? $s->side : ($s isa Circle ? $s->r : -1);
    my $u = ($s isa Square and $s->side) || ($s isa Circle && $s->r);
    my $v = !($s isa Square) || $s->side;
    my $w = $s isa Square ? ($s isa Tiny ? $s->wee : $s->side) : 0;
    return "$t $u $v $w";
}
say f(Tiny->new); say f(Square->new); say f(Circle->new); say f(Shape->new);
