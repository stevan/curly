# The refusal says how to write it: a copy written here.
use v5.42;
my Num @nums = (1, 2);
my $c = 1;
my ArrayRef[Int] $r = $c ? \@nums : \@nums;
say "@$r";
