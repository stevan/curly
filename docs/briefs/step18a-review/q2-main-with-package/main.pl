use v5.42;
package App;
sub f() { return "f of " . __PACKAGE__; }
say f();
say App::f();
say main::f();
