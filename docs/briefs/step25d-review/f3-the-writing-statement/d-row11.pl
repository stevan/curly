use v5.42;
my Maybe[Int] $m = 1; my Int $t = 0; while (defined $m) { $t += $m; $m = $m < 3 ? $m + 1 : undef; } say $t;
