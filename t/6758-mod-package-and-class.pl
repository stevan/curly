# kind: refused
# perl makes them one.
use v5.42;
use experimental 'class';
package A {
    sub f() {
        return 1;
    }
}
class A { }
