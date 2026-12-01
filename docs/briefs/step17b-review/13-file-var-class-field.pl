use v5.42; use experimental 'class';
my $x = "file";
role R { method rx { $x } }
class C :does(R) { field $x = "class"; method cx { $x } }
say C->new->rx, C->new->cx;
