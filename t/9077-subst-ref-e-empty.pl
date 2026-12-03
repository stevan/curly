# kind: refused
# perl takes it for undef, and warns.
use v5.42;
my $s = "ab";
$s =~ s/a//e;
