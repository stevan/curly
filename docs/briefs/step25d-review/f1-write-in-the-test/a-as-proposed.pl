use v5.42;
my Maybe[Int] $m = 3; if (defined $m && !defined($m = undef)) { my Int $n = $m; say defined($n) ? "an Int" : "undef in an Int"; }
