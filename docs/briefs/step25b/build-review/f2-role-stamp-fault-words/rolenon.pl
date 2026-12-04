use v5.42;
use experimental "class";
role Named { method name { return "n"; } }
class Rock :does(Named) { }
my Named @n = (Rock->new);
my Named %h;
my $which = $ARGV[0] // 0;
my $s = "x";
my $r = [1];
if ($which == 1) { push @n, $s; }
if ($which == 2) { $h{k} = $r; }
if ($which == 3) { my Named $x = $s; }
if ($which == 4) { my $i = 5; push @n, $i; }
say scalar(@n);
