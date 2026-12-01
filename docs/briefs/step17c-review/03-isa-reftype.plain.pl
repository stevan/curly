use v5.42;
use experimental 'class';
class ARRAY { }
class SCALAR { }
class REF { }
class CODE { }
class OBJECT { }
package Stack { sub new ($c, @v) { bless [@v], $c } }
package Box { sub new ($c, $v) { bless \$v, $c } }
package Thunk { sub new ($c, $f) { bless sub { goto &$f }, $c } }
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
