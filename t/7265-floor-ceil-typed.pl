# D410, D368: what they give is a Num, an Int where it is whole; sleep gives an Int.
use v5.42;
my Num $f = floor(2.5);
my Num $c = ceil(1e17 + 0.5);
my Int $s = sleep(0);
my Num $big = floor(1e300);
say "$f $c $s $big";
sub half(Int $n) returns Num {
    return floor($n / 2);
}
say half(7);
