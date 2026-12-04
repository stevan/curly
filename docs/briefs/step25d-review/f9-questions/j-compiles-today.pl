use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { say $m // 0; say defined($m) ? "d" : "u"; if (defined $m) { say "again"; } }
