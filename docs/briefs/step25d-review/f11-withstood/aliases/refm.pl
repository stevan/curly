use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { my $r = \$m; $$r = undef; say defined($m) ? "still" : "gone"; }
