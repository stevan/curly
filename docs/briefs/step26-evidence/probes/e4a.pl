use v5.42;
sub total(ArrayRef[Num] $xs) returns Num { my Num $t = 0; $t += $_ for $xs->@*; return $t }
my Int @counts = (1, 2, 3);
say total(\@counts);
