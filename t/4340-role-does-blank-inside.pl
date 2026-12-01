# kind: refused
# the roles perl runs it (T812): it trims the blanks.
use v5.42;
use experimental 'class';
role A { }
class C :does( A) { }
