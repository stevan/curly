# inc: t/6700-mod-order.lib
# T848: each module's statements once, depth first, before the main file's first.
use v5.42;
use Geo::Point;
use Util;
say "main starts";
say Util::twice(5);
my $p = Geo::Point->new(x => 3);
say $p->dbl;
say Util::count();
say $p->pk;
say __PACKAGE__;
say __FILE__;
