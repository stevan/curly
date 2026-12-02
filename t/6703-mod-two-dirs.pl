# inc: t/6703-mod-two-dirs.lib/a t/6703-mod-two-dirs.lib/b
# T857: the first -I directory that has the file.
use v5.42;
use M;
use N;
say M::f(), N::f();
say __FILE__;
