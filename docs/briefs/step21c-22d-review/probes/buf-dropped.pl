use v5.42;
# a handle dropped without close: perl closes (flushes) at once
sub w ($n) { open(my $o, '>', "out") or die; print {$o} "x" x $n; return; }
w(5); say -s "out";
w(9000); say -s "out";
{ open(my $o, '>>', "out") or die; print {$o} "yy"; }
say -s "out"; say -z "out" ? "z" : "nz";
