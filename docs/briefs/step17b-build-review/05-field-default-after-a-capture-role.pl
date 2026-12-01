use v5.42;
use experimental "class";
my $base = "file";
role R { field $d0 = $base; field $base = "role"; field $d = $base; method d { $d } }
class C :does(R) { }
say C->new->d;
