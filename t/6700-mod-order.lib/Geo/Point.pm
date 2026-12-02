use v5.42;
use experimental 'class';
use Util;
say "loading Geo::Point";
class Geo::Point {
    field $x :param :reader;
    method dbl {
        return Util::twice($x);
    }
    method pk {
        return __PACKAGE__;
    }
}
say __FILE__, " ", __LINE__;
1;
