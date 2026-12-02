use v5.42;
package Last;
sub sorted(@l) { return sort { say "cmp $a $b"; $a <=> $b } @l; }
sub rev(@l) { return reverse(@l); }
sub rng($n) { return (1 .. $n); }
sub rep(@l) { return (@l) x 2; }
say "Last body";
sorted(3, 1, 2);
say "between";
sorted(3, 1, 2);
