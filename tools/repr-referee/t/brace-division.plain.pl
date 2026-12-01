use v5.42;

package Bag {
    sub new ($c, %v) { bless {%v}, $c }
    sub half ($self) { return $self->{n} / 2 }
    sub third ($self) { return $self->{n} / 3 }
}
my $b1 = Bag->new(n => 12);
say $b1->half, " ", $b1->third;
