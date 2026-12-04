# kind: refused
# Nor one whose E is a Maybe (D395).
use v5.42;
my Maybe[Int] $m;
my Maybe[Int] $k;
$m //= $k;
my Int $n = $m;
