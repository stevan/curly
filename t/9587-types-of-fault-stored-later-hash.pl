# kind: fault
# And a hash made at a typed place (D374, D377).
use v5.42;
my HashRef[Bool] $on = {};
my $v = 1;
$on->{a} = true;
say $on->{a} ? "on" : "off";
$on->{b} = $v;
say "after";
