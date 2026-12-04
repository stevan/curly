use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { $m--; --$m; say $m; }
