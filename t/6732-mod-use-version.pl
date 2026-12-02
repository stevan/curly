# kind: refused
# inc: t/6732-mod-use-version.lib
# perl dies (T851): M does not define $M::VERSION--version check failed.
use v5.42;
use M 1.0;
