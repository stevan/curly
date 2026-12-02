# inc: t/6702-mod-twice.lib
# T857: a module used twice is loaded once.
use v5.42;
use M;
use M;
say M::f();
