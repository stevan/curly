# kind: refused
# inc: t/6801-mod-module-sub-named-as-class.lib
# perl calls the sub for the bare name in the module's package (T876).
use v5.42;
use experimental 'class';
use Mm;
