# A role's requirement says what it returns, and a call through the role has that type (D388).
use v5.42;
use experimental "class";
role Named {
    method name returns Str;
    method greet(Str $who) returns Str {
        my Str $n = $self->name;
        return "hi $who from $n";
    }
}
role Sized {
    method size returns Int;
}
role Counted :does(Sized) {
    method name returns Str;
}
class Rock :does(Named) {
    method name() returns Str { return "rock"; }
}
class Pile :does(Named, Counted) {
    field Int $size :param :reader;
    field Str $name :param :reader;
}
my Named $n = Rock->new;
my Str $got = $n->name;
my Counted $c = Pile->new(size => 3, name => "pile");
my Int $size = $c->size;
my Named $also = Pile->new(size => 1, name => "heap");
say "$got $size ", $n->greet("you"), " / ", $also->greet("me"), " / ", $c->name;
