# A reference to a file's typed array taken in a named sub before its my has run: the stamp is on already (T959, D377).
use v5.42;
say first();
my Int @a = (5);
say first();
sub first() returns Int {
    my ArrayRef[Int] $r = \@a;
    push @$r, 1;
    return $r->[0] // 0;
}
