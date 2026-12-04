use v5.42;
my Maybe[Str] $m = "abc"; if (defined $m) { substr($m, 0, 1, "x"); say $m; }
