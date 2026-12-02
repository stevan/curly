# kind: dies
# inc: t/6720-mod-die-called-module.lib
# A die in a sub of an inner module, called from an outer one's statements: the outer use's tail.
use v5.42;
use Outer;
