# inc: t/6731-mod-use-empty-list.lib
# perl loads M and imports nothing (D350).
use v5.42;
use M ();
say M::f();
