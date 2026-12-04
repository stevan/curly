# Written as the refusal says, and it is a fault: behind `?:` a `[ ... ]` is made with no type (D382.1).
use v5.42;
my Num @nums = (1, 2);
my $c = 1;
my ArrayRef[Int] $r = $c ? [ @nums ] : [ @nums ];
say "@$r";
