# kind: refused
# inc: t/6730-mod-use-list.lib
# perl calls M->import with the list: M has none, and perl warns "Attempt to call undefined import method with arguments" and runs.
use v5.42;
use M qw(f);
