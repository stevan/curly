use v5.42;
use experimental 'class';
# perl's `isa` is true when the name is the referent's
# reftype, whatever the object's class: a blessed array `isa ARRAY`, a
# scalar holding a reference `isa REF`, and a `class` object `isa OBJECT`.
# The language lets a program declare classes of those names (17a builds
# `class OBJECT`), and its `isa` reads the class chain alone.

class ARRAY { }
class SCALAR { }
class REF { }
class CODE { }
class OBJECT { }

class Stack :repr(ARRAY) { }
class Box :repr(SCALAR) { }
class Thunk :repr(CODE) { }
class Plain { }

my $s = Stack->new(1, 2);
my $n = Box->new(5);
my $r = Box->new([]);
my $t = Thunk->new(sub { 1 });
my $p = Plain->new;
say "stack isa ARRAY: ", ($s isa ARRAY ? "yes" : "no");
say "box(5) isa SCALAR: ", ($n isa SCALAR ? "yes" : "no");
say "box([]) isa SCALAR: ", ($r isa SCALAR ? "yes" : "no");
say "box([]) isa REF: ", ($r isa REF ? "yes" : "no");
say "thunk isa CODE: ", ($t isa CODE ? "yes" : "no");
say "plain isa OBJECT: ", ($p isa OBJECT ? "yes" : "no");
