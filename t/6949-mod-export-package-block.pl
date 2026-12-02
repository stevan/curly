# kind: refused
# inc: t/6949-mod-export-package-block.lib
# T883: use Two qw(b) asks package Two, which has no b: the referee dies, "b" is not exported by Two.
use v5.42;
use Two;
