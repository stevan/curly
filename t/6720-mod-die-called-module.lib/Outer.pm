use v5.42;
package Outer;
use Inner;
say "outer";
Inner::f();
