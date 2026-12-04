use v5.42;
use experimental "class";
# The commonest shape of it: a role requires a name with a type, and the
# class meets it with a reader, as classes do.
role Named { method name returns Str; method greet() returns Str { return "hi " . $self->name } }
class P :does(Named) { field $name :param :reader; }
say P->new(name => "p")->greet;
