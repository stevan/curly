# T854, T865: a main file with a package line; a bare call is the package's.
use v5.42;
use experimental 'class';
package App;
sub f() {
    return "f of " . __PACKAGE__;
}
sub g($n) {
    return $n < 1 ? f() : g($n - 1);
}
class Kk {
    method m {
        return App::f() . " in " . __PACKAGE__;
    }
}
say f();
say App::f();
say g(3);
say Kk->new->m;
my $r = \&f;
my $s = \&App::f;
say $r == $s ? "one sub" : "two";
say $r->();
say __PACKAGE__;
