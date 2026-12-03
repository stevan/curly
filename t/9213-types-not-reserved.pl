# The types' names and returns are no reserved words: a sub, a method and a key may have them (T946).
use v5.42;
use experimental "class";
sub Int($x) { return int($x); }
sub Maybe($x) { return $x // "nothing"; }
sub returns($x) returns Str { return "returns $x"; }
class Box {
    method Str { return "a box"; }
    method returns { return "method"; }
}
my %h = (Int => 1, returns => 2, Maybe => 3);
say Int(3.7);
say Maybe(undef);
say returns(5);
say Box->new->Str, " ", Box->new->returns;
say $h{Int} + $h{returns} + $h{Maybe};
