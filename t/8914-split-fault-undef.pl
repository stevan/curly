# kind: fault
# D48: undef where a string is wanted, as split reads its string; perl warns and gives no fields.
use v5.42;
say "before";
my $u;
my @f = split /,/, $u;
say scalar(@f);
