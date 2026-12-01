# kind: refused
# the roles perl takes R::helper, which it has not (T433).
use v5.42;
use experimental 'class';
sub helper($n) {
    return "h$n";
}
role R { method m { \&helper } }
