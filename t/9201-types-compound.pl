# OP= and ++ on a typed variable, each $v = $v OP e (T950).
use v5.42;
my Int $n = 5;
$n++; ++$n; $n--; $n += 2; $n -= 1; $n *= 3; $n %= 16; $n <<= 2; $n |= 1; $n &= 63; $n ^= 2; $n >>= 1;
say $n;
my Num $x = 5;
$x /= 2; $x **= 2; $x++; $x += 0.5; $x -= 1;
say $x;
my Str $s = "a";
$s .= "b"; $s x= 2; $s ||= "z"; $s &&= "y"; $s //= "q";
say $s;
my Maybe[Int] $m;
$m //= 3;
$m += 1;
say $m;
my Maybe[Int] $u;
$u++;
say $u;
for (my Int $k = 0; $k < 3; $k++) {
    say $k;
}
