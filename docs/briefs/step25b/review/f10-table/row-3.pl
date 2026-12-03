use v5.42;
my @a = (1); $#a = 3; say defined($a[2]) ? "defined" : "undef"; say scalar(@a);
