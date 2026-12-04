use v5.42;
my Maybe[Int] $m = 3; say $m + 1 if defined $m; say "none" unless defined $m; my @seen; push @seen, $m--  while defined($m) && $m > 0; say "@seen";
