# What the operators and builtins of strings give, each held under CURLY_TYPE_CHECK_ALL (T948, T953).
use v5.42;
my Int $i = 7; my Int $j = -3; my Num $x = 2.5; my Str $s = "abc"; my Str $d = "12";
my Bool $t = true; my Bool $f = false; my $any = "9";
my @a = (1, 2, 3); my %h = (k => 1);
{ my Str $r = $i . $j; say $r; }
{ my Str $r = $t . $f; say $r; }
{ my Str $r = $x . ""; say $r; }
{ my Str $r = $s x 2; say $r; }
{ my Str $r = $i x 2; say $r; }
{ my Str $r = $s x 0; say "[$r]"; }
{ my Str $r = "$i and $s"; say $r; }
{ my Str $r = "$t"; say $r; }
{ my Int $r = $s cmp $d; say $r; }
{ my Int $r = ord($s); say $r; }
{ my Int $r = ord(""); say $r; }
{ my Int $r = index($s, "c"); say $r; }
{ my Int $r = index($s, "z"); say $r; }
{ my Int $r = rindex($s, "b", 2); say $r; }
{ my Int $r = length($s); say $r; }
{ my Int $r = length($i); say $r; }
{ my Int $r = length($t); say $r; }
{ my Int $r = length($x); say $r; }
{ my Maybe[Int] $r = length($any); say $r; }
{ my Maybe[Int] $r = length($h{zz}); say defined($r) ? $r : "undef"; }
{ my Int $r = scalar(@a); say $r; }
{ my Int $r = $#a; say $r; }
{ my Int $r = scalar(%h); say $r; }
{ my Int $r = ($s =~ tr/a-b//); say $r; }
{ my Str $r = uc($s); say $r; }
{ my Str $r = lc($i); say $r; }
{ my Str $r = ucfirst($s); say $r; }
{ my Str $r = lcfirst($t); say $r; }
{ my Str $r = quotemeta($s); say $r; }
{ my Str $r = chr(65); say $r; }
{ my Str $r = join(",", @a); say $r; }
{ my Str $r = join(",", $i); say $r; }
{ my Str $r = sprintf("%d", $i); say $r; }
{ my Str $r = substr($s, 1); say $r; }
{ my Str $r = substr($s, 0, 2); say $r; }
{ my Str $r = substr($i, 0, 1); say $r; }
{ my Str $r = scalar reverse($s); say $r; }
{ my Str $r = scalar reverse($i); say $r; }
{ my Str $r = ref(\@a); say $r; }
{ my Str $r = ref($i); say "[$r]"; }
{ my Str $r = ($s =~ tr/a/z/r); say $r; }
{ my Str $r = ($s =~ s/b/B/r); say $r; }
{ my Str $r = ($s =~ s/q/B/r); say $r; }
{ my Str $five = 5; my Str $r = ($five =~ s/q/B/r); say $r; }
{ my Int $n = 5; chomp($n); my Int $r = $n; say $r; }
{ my Maybe[Str] $r = <STDIN>; say defined($r) ? "line" : "undef"; }
