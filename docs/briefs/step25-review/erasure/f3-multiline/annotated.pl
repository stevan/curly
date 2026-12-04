use v5.42;
my Maybe[
    Int
] $m = 3;
sub f($x)
    returns
    Int
{ $x }
say f($m);
die "stop";
