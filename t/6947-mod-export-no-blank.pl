# kind: refused
# inc: t/6947-mod-export-no-blank.lib
# T882: perl reads ($x) as the attribute's argument, and the sub has no signature: Global symbol "$x" requires explicit package name; with no $x in the body, Invalid CODE attribute: export($x).
use v5.42;
use Tight qw(f);
