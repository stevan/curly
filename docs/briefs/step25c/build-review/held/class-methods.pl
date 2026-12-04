use v5.42;
use experimental "class";
# A class method has its type on a class's name, and is found as the program runs on $class.
class A { sub kind($class) returns Int { return 1 } sub twice($class) returns Int { my Int $k = $class->kind; return $k } sub mk($class, ArrayRef[Int] $ys, Int $n = 2) { return "A @$ys $n" } }
class B :isa(A) { }
class D :isa(B) { sub kind($class) returns Str { return "x" } }
my Int $k = B->kind; say $k; my Str $j = D->kind; say $j; say A->mk([1]); say B->mk([2], 3);
my Int $t = A->twice; say $t; my Int $v = D->twice; say $v;
