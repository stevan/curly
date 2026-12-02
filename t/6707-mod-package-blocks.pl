# T854: package NAME { subs } in any file; a bare call there is that package's; a name of two parts.
use v5.42;
my $calls = 0;
sub f() {
    return "main f";
}
package Q {
    sub f() {
        $calls++;
        return "Q f";
    }
    sub g() {
        return f() . "!";
    }
}
package R::S {
    sub f() {
        return "R::S f " . __PACKAGE__;
    }
}
say f();
say main::f();
say Q::f();
say Q::g();
say R::S::f();
say $calls;
say __PACKAGE__;
my @subs = (\&f, \&Q::f, \&R::S::f);
say join ", ", map { $_->() } @subs;
