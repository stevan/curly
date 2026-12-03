# kind: refused
# A typed variable's type is known as it compiles (D379).
use v5.42;
my Int @a;
my Str $s = "x";
$a[0] = $s;
