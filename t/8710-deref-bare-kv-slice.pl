# kind: refused
# D328.
use v5.42;
my $h = {a => 1};
say %$h{a};
