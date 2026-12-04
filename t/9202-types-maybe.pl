# Maybe[T] holds undef, and // makes a T of it (D369).
use v5.42;
my Maybe[Int] $m;
my Maybe[Int] $five = 5;
my Maybe[Str] $s = undef;
say defined($m) ? "defined" : "undef";
my Int $aa = $m // 0;
my Int $bb = $five // 0;
my Int $c = $five // die "no five";
my Str $t = $s // "none";
say "$aa $bb $c $t";
$m = 7;
$m = undef;
$s = "now";
say defined($m) ? "defined" : "undef";
say $s;
