use v5.42;
use experimental 'class';

# What the review of 17c found the scanner misread or refused (findings 4
# to 7): `{y}` and `->$#*`, a variable named as a list operator before `/`,
# a pattern after `say`, `__CLASS__` in a default, a method named `field`,
# and a header over lines.
class Point :repr(HASH) {
    method x () { return $self->{x} }
    method y () { return $self->{y} }
    method half () { my $map = $self->{x}; return $map / 2 }
    method field ($k) { return $self->{$k} }
}

class Stack :repr(ARRAY)
{
    method top () { my $i = $self->$#*; return $self->[$i] . " " . __CLASS__ }
    method label ($x = __CLASS__) { return $x }
    method sum (
        $x,
        $y,
    )
    {
        return $x + $y + scalar @$self;
    }
    method braces () { say /}/ ? "brace" : "none" for "a}"; return __LINE__ }
}
class Sub :isa(Stack) { }

my $p = Point->new(x => 8, y => 2);
say $p->y, " ", $p->half, " ", $p->field("x");
my $s = Sub->new(1, 2, 3);
say $s->top, " ", $s->label, " ", $s->sum(10, 20);
say $s->braces;
