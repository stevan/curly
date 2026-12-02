# inc: t/6931-mod-import-module-named-b.lib
# T889: a module of the program's called B beside an export; the referee loads no B of its own.
use v5.42;
use A qw(f);
say f(1);
