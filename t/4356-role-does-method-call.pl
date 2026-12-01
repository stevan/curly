# kind: refused
# the roles perl runs it (T806): ->does("R") is true.
use v5.42;
use experimental 'class';
role R { }
class C :does(R) { }
say C->new->does("R");
