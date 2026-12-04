# kind: refused
# $a[0] .= e is $a[0] = $a[0] . e, a Str (T950).
use v5.42;
my Int @a = (1);
$a[0] .= "x";
