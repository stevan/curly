use v5.42;
sub total(Str $s, ArrayRef[Int] $xs) returns Int { my Int $t = 0; $t += $_ for $xs->@*; return $t }
my Int $go = 1;
say total("a", $go ? [1, 2] : [3, 4]);
