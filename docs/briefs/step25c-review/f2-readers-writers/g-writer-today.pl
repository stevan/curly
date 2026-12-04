use v5.42;
use experimental "class";
class A { field Int $n :reader :writer = 1; sub make(Str $class, ArrayRef[Int] $xs) returns A { return $class->new } }
my A $o = A->new;
my ArrayRef[Int] $l = [1];
say ref A->make($l);
say $o->set_n("x")->n;
