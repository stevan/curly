use v5.42;
my Maybe[Int] $m = 3; my $f = sub ($p = ($m = undef)) { return 1; }; if (defined $m) { $f->(); say defined($m) ? "still" : "gone"; }
