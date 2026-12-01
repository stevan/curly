# kind: fault
use v5.42;
use experimental 'class';
role R { field $n :param; method n { $n } }
class C :does(R) { field $m :param = 1; }
say(1);
C->new(m => 2);
say(2);
