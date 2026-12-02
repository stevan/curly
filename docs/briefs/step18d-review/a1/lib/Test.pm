use v5.42;
package Test;
sub ok :export ($t, $name = "") { say(($t ? "ok" : "not ok"), " - $name"); return $t }
sub is :export ($g, $w, $name = "") { ok($g eq $w, $name) }
sub helper ($x) { $x + 1 }
1;
