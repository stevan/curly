# T875: __PACKAGE__ before => and alone in a subscript is the string; in a string it is not read.
use v5.42;
package App;
my %h = (__PACKAGE__ => 1, App => 2);
say join ",", sort keys %h;
say $h{__PACKAGE__};
say $h{+__PACKAGE__};
say "__PACKAGE__";
say __PACKAGE__ . "::x";
say length __PACKAGE__;
