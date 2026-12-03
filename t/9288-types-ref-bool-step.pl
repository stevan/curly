# kind: refused
# ++ on a Bool leaves an Int (T949).
use v5.42;
my Bool $t = true;
$t++;
