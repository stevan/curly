# kind: refused
# inc: t/6748-mod-package-not-the-file.lib
# perl takes it (T852): the subs are Other's, and Util::f is undefined.
use v5.42;
use Util;
