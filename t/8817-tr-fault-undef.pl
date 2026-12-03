# kind: fault
# D48: undef where a string is wanted, as a tr reads its value; perl warns and goes on with the empty string.
use v5.42;
say "before";
my $u;
my $n = ($u =~ tr/a//);
say $n;
