# kind: fault
# The referee dies: a CODE's new takes one code reference (D340); perl would bless the array (T830).
use v5.42;
use experimental 'class';
class Supplier :repr(CODE) { }
say "before";
Supplier->new([1]);
