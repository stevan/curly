use v5.42;
package Deep;
sub down($n) { return $n == 0 ? 0 : 1 + down($n - 1); }
