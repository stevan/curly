# inc: t/9221-types-module.lib
# Types in a module, and its typed subs called from the file that uses it.
use v5.42;
use Shape25;
say Shape25::area(3, 4);
say Shape25::label("box");
my Rect25 $r = Rect25->new(w => 2, h => 5);
say $r->area;
