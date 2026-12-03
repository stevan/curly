# A role's name is a type: an object of a class that does it (D366).
use v5.42;
use experimental "class";
role Named {
    field Str $name :param;
    method name returns Str { return $name; }
}
role Loud :does(Named) {
    method shout returns Str { return uc($self->name); }
}
class Dog :does(Loud) {
}
class Puppy :isa(Dog) {
}
sub call(Named $n) returns Str {
    return $n->name;
}
sub yell(Loud $l) returns Str {
    return $l->shout;
}
my Named $d = Dog->new(name => "rex");
my Loud $p = Puppy->new(name => "pip");
say call($d);
say call($p);
say yell($p);
