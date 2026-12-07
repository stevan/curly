# D410: named unary operators: the operand is all that binds tighter, and brackets end it.
use v5.42;
say floor 2.5 + 1;
say ceil 1.2 . "5";
say ceil(1.2) + 1;
say floor(2.5) . "x";
say floor 7 / 2;
say ceil 7 / 2, "|", floor -7 / 2;
say floor 2.5 > 2 ? "more" : "not more";
my @r = map { floor($_ / 2) } 1 .. 6;
say "@r";
my @c = map { ceil $_ / 2 } 1 .. 6;
say "@c";
say floor(2.5), ceil(2.5);
say -floor(2.5), -ceil(-2.5);
say !floor(0.5) ? "zero" : "not";
