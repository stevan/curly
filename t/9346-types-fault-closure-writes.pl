# kind: fault
# A closure's write of an Any is tested where it is.
use v5.42;
my Int $total = 0;
my $add = sub ($k) { $total = $k; };
$add->(2);
say $total;
$add->("x");
say "after";
