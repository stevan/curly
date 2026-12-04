# kind: fault
# What a sub returns is held to its stamp (D377).
use v5.42;
sub wrap($x) returns ArrayRef[Int] {
    return $x;
}
my Int @a = (1);
say scalar(@{ wrap(\@a) });
my $w = wrap([1]);
say "after";
