use v5.42;
# The same with an opening bracket in a string: one more level to close.
my $s = "axb";
$s =~ s{x}{"a{"}e;
say $s;
