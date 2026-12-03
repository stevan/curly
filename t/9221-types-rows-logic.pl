# What comparisons, the logical operators and the tests give, each held under CURLY_TYPE_CHECK_ALL (T953).
use v5.42;
use experimental "class";
class P { field $n :param = 1; method me returns Str { my Str $c = __CLASS__; return $c; } }
my Int $i = 7; my Int $j = -3; my Num $x = 2.5; my Str $s = "abc"; my Str $d = "12";
my Bool $t = true; my Bool $f = false; my $any = "9";
my @a = (1, 2, 3); my %h = (k => 1);
{ my Bool $r = $i < $j; say $r ? "t" : "f"; }
{ my Bool $r = $i >= $j; say $r ? "t" : "f"; }
{ my Bool $r = $i == $j; say $r ? "t" : "f"; }
{ my Bool $r = $i != $j; say $r ? "t" : "f"; }
{ my Bool $r = $s lt $d; say $r ? "t" : "f"; }
{ my Bool $r = $s ge $d; say $r ? "t" : "f"; }
{ my Bool $r = $s eq $d; say $r ? "t" : "f"; }
{ my Bool $r = $s ne $d; say $r ? "t" : "f"; }
{ my Bool $r = !$i; say $r ? "t" : "f"; }
{ my Bool $r = !$s; say $r ? "t" : "f"; }
{ my Bool $r = !!$any; say $r ? "t" : "f"; }
{ my Bool $r = (not $i); say $r ? "t" : "f"; }
{ my Bool $r = ($i xor $j); say $r ? "t" : "f"; }
{ my Bool $r = defined($any); say $r ? "t" : "f"; }
{ my Bool $r = exists $h{k}; say $r ? "t" : "f"; }
{ my Bool $r = exists $h{z}; say $r ? "t" : "f"; }
{ my Bool $r = ($s =~ /b/); say $r ? "t" : "f"; }
{ my Bool $r = ($s !~ /b/); say $r ? "t" : "f"; }
{ my $o = P->new; my Bool $r = $o isa P; say $r ? "t" : "f"; }
{ my Bool $r = +$t; say $r ? "t" : "f"; }
{ my Int $r = $i || 3; say $r; }
{ my Int $r = $i && $j; say $r; }
{ my Int $z = 0; my Int $r = $z && $j; say $r; }
{ my Int $z = 0; my Int $r = $z || $j; say $r; }
{ my Str $r = $s || $i; say $r; }
{ my Maybe[Int] $m = undef; my Int $r = $m // 5; say $r; }
{ my Maybe[Int] $m = 4; my Int $r = $m // 5; say $r; }
{ my Maybe[Int] $m = 6; my Int $r = $m // die "none"; say $r; }
{ my Maybe[Str] $m = undef; my Maybe[Str] $r = $m || undef; say defined($r) ? $r : "undef"; }
{ my Int $r = $t ? $i : $j; say $r; }
{ my Num $r = $t ? $i : $x; say $r; }
{ my Maybe[Int] $r = $f ? $i : undef; say defined($r) ? $r : "undef"; }
{ my Str $r = +$s; say $r; }
{ my Maybe[Str] $r = blessed(P->new); say $r; }
{ my Maybe[Str] $r = blessed($i); say defined($r) ? $r : "undef"; }
{ my Maybe[Str] $r = reftype(\@a); say $r; }
{ my Maybe[Str] $r = reftype($s); say defined($r) ? $r : "undef"; }
{ my Maybe[Int] $r = refaddr($s); say defined($r) ? $r : "undef"; }
{ my Maybe[Int] $r = refaddr(\@a); say defined($r) ? "addr" : "undef"; }
{ my P $r = P->new(n => 2); say ref($r); say $r->me; }
