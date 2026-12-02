# kind: refused
# inc: t/6743-mod-unseen-isa-attribute.lib
# perl takes it; with no file loaded it would load Base.pm (T859).
use v5.42;
use experimental 'class';
use A;
class Kid :isa(Base) { }
