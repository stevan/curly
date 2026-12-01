# `EXPR does NAME` (D333): an object of a class that does the role, its
# parents' roles and its roles' roles counted; undef is false; the row and
# the rules of `isa` (T810). And a method call that reaches a role's method
# in one class and a class's in another, its shape the method's (D172).
use v5.42;
use experimental 'class';
role Eq { method equals($o) { $self->key eq $o->key } method key; }
role Ord :does(Eq) { method less($o) { $self->key lt $o->key } }
role Show { method show { "<" . $self->key . ">" } }
class Word :does(Ord, Show) {
    field $w :param;
    method key { $w }
}
class Loud :isa(Word) { }
class Plain {
    method key { "plain" }
}
my @things = (Word->new(w => "a"), Loud->new(w => "b"), Plain->new, undef);
for my $t (@things) {
    my $name = defined $t ? ref $t : "undef";
    say $name, ": ", join(" ", map { $_ ? 1 : 0 } ($t does Eq), ($t does Ord), ($t does Show));
}
my $x = Word->new(w => "x");
say $x does Ord ? "yes" : "no";
say $x does Show == 1 ? "one" : "other";
say !($x does Show) ? "not" : "does";
say(($x does Eq) && ($x isa Word) ? "both" : "no");
say $x->equals(Word->new(w => "x")) ? "equal" : "differ", " ", $x->less(Word->new(w => "y")) ? "less" : "not less", " ", $x->show;
my @list = grep { $_ does Show } grep { defined } @things;
say scalar(@list);

# One method name, a list from a role in one class and one value in another.
role Pair { method parts { return (1, 2) } }
class HasPair :does(Pair) { }
class OneValue { method parts { return 7 } }
for my $o (HasPair->new, OneValue->new) {
    my @all = $o->parts;
    say scalar(@all), " ", join(",", @all);
}
my $one = OneValue->new->parts;
say $one;
