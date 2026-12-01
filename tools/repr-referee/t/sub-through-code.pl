use v5.42;
use experimental 'class';

# `__SUB__` in the code a CODE instance wraps. The referee's wrapper is
# `sub { goto &$f }`, so inside $f `__SUB__` is $f itself: a plain CODE,
# `==` to $f. The proposal's wrapper is a new code block holding $f's
# function, and the language's `__SUB__` is "the reference the sub was
# called through" (codegen.ts, `*self`): the instance, `ref` Supplier.
class Supplier :repr(CODE) {
    method get () { return $self->() }
}

my $f;
$f = sub { return ref(__SUB__) . " " . (__SUB__ == $f ? "f" : "not f") };
my $s = Supplier->new($f);
say $f->();
say $s->();
say $s->get;
