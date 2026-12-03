# kind: fault
# my CLASS @a is Perl, and holds the array to nothing there (T963).
use v5.42;
use experimental "class";
class Point { }
sub pass($o) { return $o; }
say "before";
my Point @ps = (pass("not a point"), pass(3));
say "ok @ps";
