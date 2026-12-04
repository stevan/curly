# kind: fault
# A hash through a reference (D374).
use v5.42;
my Bool %on;
my $r = \%on;
$r->{a} = true;
say $on{a} ? "on" : "off";
$r->{b} = 1;
say "after";
