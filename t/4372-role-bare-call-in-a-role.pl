# kind: refused
# the roles perl dies at the call (T433): Undefined subroutine &R::helper.
use v5.42;
use experimental 'class';
sub helper($n) {
    return "h$n";
}
role R { method m { helper(1) } }
