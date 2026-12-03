# kind: refused
# += on a Bool leaves an Int (T950).
use v5.42;
my Bool $f = false;
$f += 0;
