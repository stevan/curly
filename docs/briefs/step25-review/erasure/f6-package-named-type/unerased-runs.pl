use v5.42;
use experimental "class";
package Int { sub parse($s) { return int($s) } } my Int $x = Int::parse("5"); say $x; for my Int $i (1, 2) { say $i }
