# kind: refused
# the roles perl dies (17b-required-missing): Method 'name' is required but not provided by "C".
use v5.42;
use experimental 'class';
role R { method name; }
class C :does(R) { }
