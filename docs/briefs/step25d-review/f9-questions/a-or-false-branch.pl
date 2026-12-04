use v5.42;
my Maybe[Int] $m; my Maybe[Int] $k = 1; if (!defined($m) || !defined($k)) { say "one undef"; } else { say "both"; }
