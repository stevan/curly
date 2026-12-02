# inc: t/6928-mod-import-nested-name.lib
# D350: a module two names deep; the import is its last package's sub.
use v5.42;
use Geo::Calc qw(area);
say area(3, 4);
say Geo::Calc::area(1, 1);
