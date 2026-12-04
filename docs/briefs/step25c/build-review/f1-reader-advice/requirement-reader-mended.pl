use v5.42;
use experimental "class";
role Named { method name returns Str; method greet() returns Str { return "hi " . $self->name } }
class P :does(Named) { field Str $name :param :reader; }
say P->new(name => "p")->greet;
