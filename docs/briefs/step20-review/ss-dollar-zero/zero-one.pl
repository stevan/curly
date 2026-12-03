use v5.42;
# $01: perl does not compile it.
my $s = "ab"; $s =~ s/(a)/[$01]/; say $s;
