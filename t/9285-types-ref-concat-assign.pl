# kind: refused
# $n .= e is $n = $n . e, a Str (T950).
use v5.42;
my Int $n = 5;
$n .= "a";
