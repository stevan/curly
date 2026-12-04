# kind: refused
# A $v //= E that may not run narrows nothing (T975).
use v5.42;
my Maybe[Int] $m;
my $c = 0;
$m //= 5 if $c;
my Int $n = $m;
