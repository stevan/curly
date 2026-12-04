# kind: fault
# D402: the file is known by what it is, not by its name: -s through another path to it.
use v5.42;
mkdir("d");
open(my $f, ">", "d/a") or die "no\n";
print $f "hello";
say -s "./d/../d/a";
