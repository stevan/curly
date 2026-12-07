# kind: refused
# perl asks of a file called a.txt, which may be what was meant, or not.
use v5.42;
my $n = "a";
say -e($n) . ".txt";
