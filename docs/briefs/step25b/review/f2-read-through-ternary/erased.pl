use v5.42;
# HOLE if a read is typed `Int` (Q2 (a): "a T"): types.ts joins the arms
# of ?: and of || (lines 228, 379), Int with Int is Int, Int <: Int is
# "proven", and a proven test is made only under CURLY_TYPE_CHECK_ALL.
my     @a = (1);
my $c = 1;
my     $x = $c ? $a[5] : 0;
my     $y = $a[5] || $a[6];
say defined $x ? "x defined" : "x undef";
say defined $y ? "y defined" : "y undef";
