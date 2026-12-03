use v5.42;
my @a; $a[3] = 1; say scalar(@a); say defined($a[0]) ? "defined" : "undef";
