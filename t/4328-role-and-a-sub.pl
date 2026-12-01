# kind: refused
# the roles perl runs it, and `does R` calls the sub (T817): 0 where the object does R.
use v5.42;
use experimental 'class';
sub R() {
    return "Q";
}
role R { }
