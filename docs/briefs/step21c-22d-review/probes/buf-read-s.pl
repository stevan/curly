use v5.42;
# open for reading only: -s is the system's, fine. Append handle: size before any write is the old size in both.
open(my $o, '>', "a") or die; print {$o} "hello"; close($o);
open(my $i, '<', "a") or die; say -s "a"; close($i);
open(my $ap, '>>', "a") or die; say -s "a"; print {$ap} "x"; say -s "a"; close($ap); say -s "a";
