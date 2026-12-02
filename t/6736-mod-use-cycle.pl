# kind: refused
# inc: t/6736-mod-use-cycle.lib
# perl runs B's statements before A's subs exist (T858).
use v5.42;
use A;
