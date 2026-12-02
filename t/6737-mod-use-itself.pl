# kind: refused
# inc: t/6737-mod-use-itself.lib
# perl takes it: the file is in %INC as it loads.
use v5.42;
use A;
