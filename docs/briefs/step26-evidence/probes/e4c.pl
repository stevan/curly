use v5.42;
sub total(Str $s, ArrayRef[Int] $xs) returns Int { my Int $t = 0; $t += $_ for $xs->@*; return $t }
say total(uc("a"), [1, 2]);
