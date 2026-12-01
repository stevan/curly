# kind: refused
# the roles perl dies (17b-names-class): Cannot define role "R" as it is already a class.
use v5.42;
use experimental 'class';
class R { }
role R { }
