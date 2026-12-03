use v5.42;
use experimental "class";
# Already Perl, with no annotation erased: perl 5.42 takes it and prints.
class Point { field $x :param; }
my Point @ps = ("not a point", 3);
my Point %h = (a => 1);
say "ok @ps $h{a}";
