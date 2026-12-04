use v5.42;
use experimental "class";
class A { method add(ArrayRef[Int] $xs) { return scalar @$xs } }
role R { method add(ArrayRef[Num] $xs) { return "R:" . scalar @$xs } }
class B :isa(A) :does(R) { }
my A $o = B->new;
my ArrayRef[Int] $l = [1, 2];
say $o->add($l);
