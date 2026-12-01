use v5.42;

package Point {
    sub new ($c, %v) { bless {%v}, $c }
    sub x ($self) { return $self->{x} }
    sub y ($self) { return $self->{y} }
    sub half ($self) { my $map = $self->{x}; return $map / 2 }
    sub field ($self, $k) { return $self->{$k} }
}

package Stack {
    sub new ($c, @v) { bless [@v], $c }
    sub top ($self) { my $i = $self->$#*; return $self->[$i] . " " . ref $self }
    sub label ($self, $x = ref $self) { return $x }
    sub sum ($self, $x, $y) { return $x + $y + scalar @$self }
    sub braces ($self) { say /}/ ? "brace" : "none" for "a}"; return 26 }
}
package Sub { our @ISA = ('Stack') }

my $p = Point->new(x => 8, y => 2);
say $p->y, " ", $p->half, " ", $p->field("x");
my $s = Sub->new(1, 2, 3);
say $s->top, " ", $s->label, " ", $s->sum(10, 20);
say $s->braces;
