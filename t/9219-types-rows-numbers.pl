# What the operators of numbers give, each held under CURLY_TYPE_CHECK_ALL (T947, T953).
use v5.42;
my Int $i = 7; my Int $j = -3; my Int $big = 4611686018427387904; my Num $x = 2.5; my Num $w = 4.0;
my Str $d = "12"; my Bool $t = true; my Bool $f = false; my $any = "9";
{ my Int $r = $i + $j; say $r; }
{ my Int $r = $i - $big; say $r; }
{ my Int $r = $i * $j; say $r; }
{ my Int $r = $t + $t; say $r; }
{ my Int $r = $t * $i; say $r; }
{ my Int $r = -$i; say $r; }
{ my Int $r = -$t; say $r; }
{ my Int $r = -$f; say $r; }
{ my Int $r = +$i; say $r; }
{ my Num $r = $x + $i; say $r; }
{ my Num $r = $w + $i; say $r; }
{ my Num $r = $d + $i; say $r; }
{ my Num $r = $i / $j; say $r; }
{ my Num $r = $big / 2; say $r; }
{ my Num $r = $i ** 2; say $r; }
{ my Num $r = 2 ** 0.5; say $r; }
{ my Num $r = -$x; say $r; }
{ my Num $r = -$d; say $r; }
{ my Int $r = $i % $j; say $r; }
{ my Int $r = $x % 2; say $r; }
{ my Int $r = $d % 5; say $r; }
{ my Int $r = $any % 5; say $r; }
{ my Int $r = $i << 2; say $r; }
{ my Int $r = $i >> 1; say $r; }
{ my Int $r = $i & 3; say $r; }
{ my Int $r = $i | 8; say $r; }
{ my Int $r = $i ^ 5; say $r; }
{ my Int $r = ~$j; say $r; }
{ my Int $r = $x | 1; say $r; }
{ my Int $r = $d & 4; say $r; }
{ my Int $r = $i <=> $j; say $r; }
{ my Int $r = $x <=> $w; say $r; }
{ my Num $r = int($x); say $r; }
{ my Num $r = int(1e20); say $r; }
{ my Num $r = abs($j); say $r; }
{ my Num $r = abs(-1e19); say $r; }
{ my Num $r = sqrt($w); say $r; }
{ my Num $r = sin(0); say $r; }
{ my Num $r = cos(0); say $r; }
{ my Num $r = exp(0); say $r; }
{ my Num $r = log(1); say $r; }
{ my Num $r = atan2(0, 1); say $r; }
{ srand(1); my Num $r = rand(1); say $r < 1 ? "rand" : "no"; }
{ my Int $r = time; say $r > 0 ? "time" : "no"; }
{ my Int $r = hex("ff"); say $r; }
{ my Int $r = hex("7fffffff"); say $r; }
{ my Int $r = oct("0x1f"); say $r; }
{ my Int $r = oct("755"); say $r; }
{ my Int $r = int(10 / 2); say $r; }
