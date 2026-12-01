# kind: refused
# the roles perl runs it (T803): the second is taken in silence.
use v5.42;
use experimental 'class';
role R { }
class C :does(R, R) { }
