# kind: fault
# D404, T984: readdir of a file's handle; perl warns, readdir() attempted on handle $f opened with open(), and gives undef.
use v5.42;
open(my $f, ">", "a") or die "no\n";
my $n = readdir($f);
say defined($n) ? "name" : "undef";
