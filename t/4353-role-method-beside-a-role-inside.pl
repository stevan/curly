# kind: refused
# the roles perl dies (T817): a method N of C beside a role C::N.
use v5.42;
use experimental 'class';
role C::N { }
class C { method N { 1 } }
