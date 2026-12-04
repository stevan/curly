# An element of a typed container, taken into a variable, is narrowed as one (D376, D391).
use v5.42;
my Int @a = (1);
$a[2] = 3;
my Int $t = 0;
for my $i (0 .. 2) {
    my Maybe[Int] $e = $a[$i];
    next unless defined $e;
    $t += $e;
}
say $t;
