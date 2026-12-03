use v5.42;
use experimental "class";
role Named { method name { return "n"; } }
class Rock :does(Named) { }
my Named @n = (Rock->new);
my $s = "x";
my $r = \@n;
$r->[1] = $s;
say "stored";
my $v = $n[1];
say "read: $v";
