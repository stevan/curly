# kind: fault
# A store through a typed reference is held to the stamp its container was made with (D374, D377).
use v5.42;
my ArrayRef[Int] $r = [1];
my $v = "x";
push @$r, 2;
say "@$r";
push @$r, $v;
say "after";
