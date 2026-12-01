use v5.42;
use experimental 'class';
class Bag :repr(HASH) {
    method half () { return $self->{n} / 2 }
    method third () { return $self->{n} / 3 }
}
my $b1 = Bag->new(n => 12);
say $b1->half, " ", $b1->third;
