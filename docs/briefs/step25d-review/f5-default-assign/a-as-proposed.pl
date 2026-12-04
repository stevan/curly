use v5.42;
sub f() { return undef; } my Maybe[Int] $m; $m //= f(); my Int $n = $m; say defined($n) ? "an Int" : "undef in an Int";
