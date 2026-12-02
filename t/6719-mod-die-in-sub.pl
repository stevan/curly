# kind: dies
# inc: t/6719-mod-die-in-sub.lib
# A die in a module's sub, called from the main file's statements, has no tail; and one caught as a module loads has none.
use v5.42;
use M;
say "main";
M::f();
