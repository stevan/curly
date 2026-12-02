# kind: refused
# inc: t/6740-mod-unseen-sub.lib
# perl calls it: B was loaded by A.
use v5.42;
use A;
say B::g();
