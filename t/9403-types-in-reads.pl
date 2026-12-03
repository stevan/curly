# A read of an element is a Maybe[T]: written at a typed place it is tested there, and // makes a T of it (D376, T958).
use v5.42;
my Int @a = (1, 2, 3);
my Str %h = (k => "v");
my Int $x = $a[0];
my Int $y = $a[9] // 0;
my Int $p = pop @a;
my Int $s = shift @a;
my Str $v = $h{k};
my Str $d = $h{zz} // "none";
my Str $gone = delete $h{k};
my Maybe[Int] $m = $a[9];
my Maybe[Int] $t = 1 ? $a[9] : 0;
my Int $o = $a[9] || 7;
say "$x $y $p $s $v $d $gone";
say defined($m) ? "m" : "no m", " ", defined($t) ? "t" : "no t", " $o";
sub first_of() returns Int {
    return $a[0];
}
sub get(Int $n) returns Int {
    return $n;
}
say first_of(), " ", get($a[0]);
my Int $sum = 0;
$sum += $a[0];
$sum += $_ for @a;
for my Int $n (@a) {
    $sum += $n;
}
say $sum;
