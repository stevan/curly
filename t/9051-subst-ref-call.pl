# kind: refused
# perl does not compile it: Can't modify non-lvalue subroutine call.
use v5.42;
sub f () {
    return "abc";
}
my $n = f() =~ s/a/b/;
