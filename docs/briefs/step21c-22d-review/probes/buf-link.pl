use v5.42;
# -s through a second NAME of the open file: D402 must test the file (device and inode), not the name
open(my $o, '>', "a") or die; print {$o} "hello";
say -s "./a"; say -s "../b/a"; say -z "a" ? "z" : "nz";
close($o);
