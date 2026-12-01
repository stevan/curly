use v5.42;
use experimental 'class';
role Named {
    field $name :param :reader = "anon";
    method greet () { "I am " . $self->name }
}
class Base :repr(ARRAY) {
    ADJUST { push @$self, "base" }
    method greet () { "array of " . scalar(@$self) }
}
class Sub :isa(Base) {
    ADJUST { unshift @$self, "sub" }
    method greet () { "sub: " . $self->SUPER::greet() }
}
class Person :does(Named) {
    field $items = Sub->new(1, 2);
    method items () { $items }
}
my $p = Person->new(name => "Ada");
say $p->greet;
say $p->items->greet;
say join ",", @{ $p->items };
say $p->items isa Base ? "isa" : "not";
say $p->items does Named ? "does" : "doesnt";
say ref $p->items;
