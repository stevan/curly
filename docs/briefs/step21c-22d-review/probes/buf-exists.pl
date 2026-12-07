use v5.42;
# -e/-f of a file being written: the open creates it; independent of buffering
open(my $o, '>', "out") or die; print {$o} "hello";
say -e "out" ? "e" : "no"; say -f "out" ? "f" : "no";
close($o); say -s "out";
