# The rest of a block after a statement that leaves when the test fails (D394).
use v5.42;
sub first(Maybe[Int] $n) returns Int {
    return 0 unless defined $n;
    return $n;
}
sub second(Maybe[Str] $s) returns Str {
    if (!defined $s) {
        say "none";
        return "";
    }
    my Str $t = $s;
    return uc($t);
}
sub third(Maybe[Int] $n) returns Int {
    defined($n) or return -1;
    return $n + 1;
}
sub fourth(Maybe[Int] $n) returns Int {
    die "no number\n" if !defined $n;
    return $n * 2;
}
say first(4), first(undef), " ", second("ab"), second(undef), " ", third(5), third(undef), " ", fourth(6);
my Int $sum = 0;
my Int @some = (1, 2, 3);
$#some = 4;
for my Maybe[Int] $v (@some) {
    next unless defined $v;
    my Int $n = $v;
    last if $n > 2;
    $sum += $n;
}
say $sum;
try { fourth(undef); } catch ($e) { print "caught: $e"; }
