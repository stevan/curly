# kind: refused
# Nor a string's (D393).
use v5.42;
my Maybe[Str] $s = "";
if ($s) { my Str $t = $s; }
