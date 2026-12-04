use v5.42;
my Maybe[Int] $m = 3;
sub clear() { $m = undef; return 1; }
if (defined $m) { my Int $n = $m; say $n; }
