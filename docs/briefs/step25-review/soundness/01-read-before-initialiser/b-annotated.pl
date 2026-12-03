use v5.42;
my Int $x = seen();
sub seen() returns Int { return defined($x) ? 1 : 0; }
say $x;
say seen();
