# kind: refused
# inc: t/6730-mod-use-list.lib
# perl calls M->import with the list: nothing here, M having none.
use v5.42;
use M qw(f);
