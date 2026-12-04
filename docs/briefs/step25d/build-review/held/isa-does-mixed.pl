use v5.42;
use experimental "class";
role Named { method name; }
role Loud :does(Named) { method shout() returns Str { return uc($self->name); } }
class Shape { method name() returns Str { return "shape"; } method area() returns Int { return 1; } }
class Square :isa(Shape) :does(Loud) { method name() returns Str { return "square"; } method side() returns Int { return 2; } }
class Tiny :isa(Square) { method side() returns Int { return 1; } method wee() returns Int { return 9; } }
class Circle :isa(Shape) { method name() returns Str { return "circle"; } method r() returns Int { return 3; } }
class Plain :does(Named) { method name() returns Str { return "plain"; } }

sub f(Maybe[Shape] $s, Maybe[Named] $n, $c) {
    my $r = "";
    if ($s isa Square && $s isa Tiny) { $r .= "t" . $s->wee; }
    if ($s isa Tiny || $s isa Circle) { $r .= "tc"; } else { $r .= "x"; }
    if (!($s isa Square)) { $r .= "ns"; } else { $r .= "s" . $s->side; }
    unless ($s isa Circle) { $r .= "nc"; }
    $r .= "L" . $n->shout if $n does Loud;
    if ($n does Loud && $n isa Square) { my Square $q = $n; $r .= "q" . $q->side; }
    if ($n isa Square) { my Loud $l = $n; my Shape $sh = $n; $r .= "sq" . $l->shout . $sh->area; }
    $r .= ($n ? $n->name : "undef");
    $r .= (!$s ? "nos" : $s->name);
    return 0 unless $s; 
    my Shape $z = $s;
    while ($s isa Square) { $r .= $s->side; $s = $c ? Circle->new : undef; }
    return $r . $z->area;
}
say f(Tiny->new, Tiny->new, 1); say f(Square->new, Plain->new, 0); say f(Circle->new, undef, 1); say f(undef, Square->new, 1);
