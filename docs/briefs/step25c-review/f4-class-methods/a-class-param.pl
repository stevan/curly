use v5.42;
use experimental "class";
class A {
    sub kind($class) returns Int { return 1 }
    sub show($class) { my Int $k = $class->kind; return "kind $k" }
    method inst { my Int $k = __CLASS__->kind; return "inst $k" }
}
class B :isa(A) { sub kind($class) returns Str { return "b" } }
say A->show;
say B->show;
say B->new->inst;
