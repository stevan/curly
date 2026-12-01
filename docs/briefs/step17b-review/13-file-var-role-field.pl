use v5.42; use experimental 'class';
my $x = "file";
role R { field $x = "role"; method rx { $x } }
class C :does(R) { method cx { $x } }
say C->new->rx, C->new->cx;
