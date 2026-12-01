use v5.42;
use experimental 'class';

# An undef key given to a HASH representation's `new`: D340 names an odd
# count and a key twice, and says nothing of this one.
class R :repr(HASH) { method n () { return scalar keys %$self } }
my $k;
say R->new($k, 1)->n;
say R->new($k, 1, "", 2)->n;
