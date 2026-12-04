# kind: refused
# A typed hash's reference is a HashRef, and no ArrayRef.
use v5.42;
my Str %h;
sub f(ArrayRef $xs) { return 1; }
f(\%h);
