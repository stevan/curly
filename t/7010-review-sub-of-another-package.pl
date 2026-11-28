# kind: refused
# perl runs it and prints ok: the sub is A::f, which nothing here could call (T734). The compiler wrote C that did not compile.
use v5.42;
use experimental 'class';
class A { }
sub A::f() {
    return 1;
}
say 'ok';
