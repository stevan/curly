use v5.42;
use experimental "class";
class A { field Int $n :param :reader = 1;
    sub make($class, $v) { return $class->new(n => $v, tag => [1, 2]) }
    method twin { return __CLASS__->new(n => 2, tag => [3]) } }
class B :isa(A) { field ArrayRef[Int] $tag :param :reader; }
class C :isa(A) { field ArrayRef[Str] $tag :param :reader; }
my ArrayRef[Int] $t = [9];
say scalar @{ B->new(tag => $t)->tag };
say "ok";
