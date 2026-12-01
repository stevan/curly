use v5.42;
use experimental 'class';

# The words of the referee's dies beside perl's class's: a count that
# takes `$self` in, and no place in the non-instance message.
class A :repr(ARRAY) { method m ($x) { return $x } }
try { A->new->m(1, 2) } catch ($e) { print "caught: $e" }
try { A->m(1) } catch ($e) { print "caught: $e" }
