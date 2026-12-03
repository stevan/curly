# A file's typed array reached by a named sub before its my: it is stamped already, and what fits goes in (T959).
use v5.42;
f();
my Int @a;
say "after my: @a";
push @a, 2;
say "@a";
sub f {
    push @a, 1;
}
