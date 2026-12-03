# kind: refused
# perl does not compile it: Can't modify non-lvalue subroutine call.
use v5.42;
sub f () {
    return "ab";
}
say f() =~ tr/a/b/;
