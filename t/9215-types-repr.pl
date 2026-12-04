# An instance with a representation is of its class, and what it is made of (D366, T954).
use v5.42;
use experimental "class";
class Stack :repr(ARRAY) {
    method top { return $self->[-1]; }
}
class Tally :repr(HASH) {
    method of($k) { return $self->{$k}; }
}
sub size(ArrayRef $aa) returns Int {
    return scalar(@$aa);
}
sub keys_of(HashRef $h) returns Int {
    return scalar(keys %$h);
}
my Stack $s = Stack->new(1, 2, 3);
my ArrayRef $aa = $s;
my Tally $t = Tally->new(x => 1);
my HashRef $h = $t;
say $s->top, " ", size($s), " ", size($aa), " ", size([1, 2]);
say $t->of("x"), " ", keys_of($t), " ", keys_of($h);
