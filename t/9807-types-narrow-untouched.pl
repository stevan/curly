# A variable with no type is never narrowed, and what is no region is as it was (D391, D394).
use v5.42;
use experimental "class";
class Shape { method area { return 1 } }
class Square :isa(Shape) { method side { return 3 } }
my $x = Square->new;
if ($x isa Shape) { say $x->side; }
my Maybe[Int] $m = 3;
do { say defined($m) ? "still" : "gone"; $m = undef; } while (defined $m);
my Maybe[Int] $k = 2;
for (my $i = 0; defined $k; $i++) { say $k // "undef"; $k = undef; }
my Maybe[Int] $w = 1;
if (defined $w && !defined($w = undef)) { say defined($w) ? "still" : "gone"; }
say defined($w) ? "set" : "undef";
