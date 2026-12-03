# kind: fault
# In a list assignment too (T943).
use v5.42;
sub h($v) returns Int {
    return $v;
}
my ($p) = h(7);
say $p;
my ($q) = h("x");
say "after";
