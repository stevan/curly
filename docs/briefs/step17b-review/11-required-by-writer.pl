use v5.42; use experimental 'class';
role R { method x; }
class C :does(R) { field $x :writer(x) = 3; }
say 1;
