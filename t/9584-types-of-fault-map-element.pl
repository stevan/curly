# kind: fault
# What a map gives is tested as it is stored (D377, D379).
use v5.42;
my @words = ("a", "b");
my ArrayRef[Str] $ok = [map { uc($_) } @words];
say "@$ok";
my ArrayRef[Int] $r = [map { uc($_) } @words];
say "after";
