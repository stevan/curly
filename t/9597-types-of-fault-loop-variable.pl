# kind: fault
# A loop's typed variable is tested each time round (D377).
use v5.42;
my Int @a = (1);
my @b = (2);
for my ArrayRef[Int] $row (\@a, \@b) {
    say scalar(@$row);
}
