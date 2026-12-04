# kind: fault
# A class method called on a class method's first parameter is found as the program runs, and its value is tested where it lands (T967).
use v5.42;
use experimental "class";
class A {
    sub kind($class) returns Int { return 1; }
    sub show($class) {
        my Int $k = $class->kind;
        return "kind $k";
    }
}
class B :isa(A) {
    sub kind($class) returns Str { return "b"; }
}
say A->show;
say B->show;
