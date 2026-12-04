use v5.42;
use experimental 'class';
class Stack :repr(ARRAY) { method top() { return $self->[-1]; } }
my $s = Stack->new(1, 2);
say ref($s), " ", reftype($s), " ", blessed($s);
say scalar(@$s);
