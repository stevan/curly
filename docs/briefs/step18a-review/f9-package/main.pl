use v5.42;
use Pk;
package Zed { sub p() { __PACKAGE__ } sub q() { p() } }
say __PACKAGE__, " ", Zed::q();
say __PACKAGE__->can('x') ? 1 : 0;
