use v5.42;
my Maybe[Int] $m = 3; my Maybe[Int] $u; sub pass($p) { return $p } if (defined $m) { $m = pass($m = $u) // (defined($m) ? 1 : 2); say $m; }
