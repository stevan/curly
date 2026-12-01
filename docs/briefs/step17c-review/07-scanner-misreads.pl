use v5.42;
use experimental 'class';

# In constructs the scanner reads as something else: a subscript `{y}`
# (as `y}...}` a transliteration), `->$#*` (as `#`, a comment).
class Point :repr(HASH) {
    method x () { return $self->{x} }
    method y () { return $self->{y} }
}
class Stack :repr(ARRAY) {
    method top () { my $i = $self->$#*; return $self->[$i] . " " . __CLASS__ }
}
say Point->new(x => 1, y => 2)->y;
say Stack->new(1, 2, 3)->top;
