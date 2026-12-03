use v5.42;
my     $x = seen();
sub seen()             { return defined($x) ? 1 : 0; }
say $x;
say seen();
