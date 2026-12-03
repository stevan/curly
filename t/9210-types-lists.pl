# A list of typed variables, and a typed loop variable (D365, T943).
use v5.42;
my (Int $aa, Str $bb, Maybe[Int] $c) = (1, "two");
say "$aa $bb ", defined($c) ? "c" : "no c";
my @from = (3, 4);
my (Int $x, Int $y) = @from;
say $x + $y;
($x, $y) = ($y, $x);
say "$x $y";
my (Int $p, undef, Int $q) = (7, 8, 9);
say "$p $q";
for my Int $i (1 .. 3) {
    say $i * 2;
}
for my Str $s ("a", "b") {
    say uc($s);
}
my @mixed = (1, 2.5, "three");
foreach my Str $m (@mixed) {
    say "[$m]";
}
my Int $total = 0;
for my Int $k (@from) {
    $total += $k;
}
say $total;
