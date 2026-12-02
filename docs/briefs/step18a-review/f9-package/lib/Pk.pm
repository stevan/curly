use v5.42;
use experimental 'class';
package Pk;
my %h = (__PACKAGE__ => 1);
say join ",", keys %h;
$h{__PACKAGE__} = 2;
say join ",", sort keys %h;
say $h{+__PACKAGE__} // 'undef';
say $h{(__PACKAGE__)} // 'undef';
say __PACKAGE__ . "x";
say "in string __PACKAGE__ @{[ __PACKAGE__ ]}";
my $f = sub { __PACKAGE__ };
say $f->();
sub name() { __PACKAGE__ }
class Pk::Kid {
    field $p = __PACKAGE__;
    method p() { $p . " " . __PACKAGE__ . " " . __CLASS__ }
    sub make($class) { return $class->new; }
    sub viaPkg($class) { return __PACKAGE__->new; }
}
class Pk::Grand :isa(Pk::Kid) { }
say __PACKAGE__;
say Pk::Kid->new->p;
say Pk::Grand->new->p;
say ref(Pk::Grand->viaPkg);
say __PACKAGE__ eq 'Pk' ? "eq" : "ne";
say length __PACKAGE__;
say __PACKAGE__::name();
