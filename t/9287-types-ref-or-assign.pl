# kind: refused
# $n ||= e is one or the other (T950).
use v5.42;
my Int $n = 0;
$n ||= "str";
