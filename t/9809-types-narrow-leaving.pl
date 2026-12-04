# The guards that leave by exit, by last, and written with and (D394).
use v5.42;
sub fifth(Maybe[Int] $n) returns Int {
    !defined($n) and return -1;
    return $n + 2;
}
my Int $t = 0;
for my Maybe[Int] $v (1, 2, undef, 4) {
    last unless defined $v;
    my Int $n = $v;
    $t += $n;
}
say fifth(1), fifth(undef), " $t";
my Maybe[Int] $code = 3;
exit(3) unless defined $code;
my Int $c = $code;
say $c;
