# kind: refused
# length of what may be undef is a Maybe[Int] (T948).
use v5.42;
my %h = (k => "abc");
my Int $u = length($h{zz});
