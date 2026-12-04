# Types may be added below a declaration that has none, and a return may be a type under the declared one (D385).
use v5.42;
use experimental "class";
class Base {
    method value() { return "anything"; }
    method num() returns Num { return 1.5; }
    method list() returns ArrayRef { return [1, "two"]; }
    method opt() returns Maybe[Int] { return undef; }
    method take($x, Int $n) returns Int { return $n; }
}
class Below :isa(Base) {
    method value() returns Int { return 7; }
    method num() returns Int { return 2; }
    method list() returns ArrayRef[Int] { return [1, 2]; }
    method opt() returns Int { return 5; }
    method take(Str $x, Int $n, $more = 0) returns Int { return $n + $more; }
}
my Base $base = Below->new;
my Num $n = $base->num;
my ArrayRef $l = $base->list;
my Maybe[Int] $o = $base->opt;
say $base->value, " $n ", scalar(@$l), " ", $o // "undef", " ", $base->take("x", 3);
my Below $below = Below->new;
my Int $v = $below->value;
my ArrayRef[Int] $ints = $below->list;
say $v + scalar(@$ints);
