use v5.42;
my Int $n = 3; my Num $z = 1; $z = $n = 2.5; say defined($n) ? "n=$n" : "undef";
