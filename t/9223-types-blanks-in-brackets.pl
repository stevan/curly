# Blanks before and inside a type's brackets, on its one line: erased like any type, and read as one by the oracle (D365, D371).
use v5.42;
my Maybe[ Int ] $m = 3;
my Maybe [Int] $n;
sub f(ArrayRef[ Int ] $xs) returns Maybe[ ArrayRef[Int] ] {
    return $xs;
}
my ArrayRef [ Int ] $r = [1, 2];
my $got = f($r);
say $m, " ", defined($n) ? "set" : "undef", " ", scalar(@$got);
