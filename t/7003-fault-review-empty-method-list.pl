# kind: fault
# perl prints 1 and A: an empty method with no signature gives the object back where a list is wanted (T731).
use v5.42;
use experimental 'class';
class A {
    method hook { }
}
my $o = A->new;
say 'before';
my @l = $o->hook;
say scalar(@l);
say ref($l[0]);
