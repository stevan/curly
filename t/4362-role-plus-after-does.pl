# kind: refused
# the roles perl does not compile it (T810-plus): Bareword "R" not allowed while "strict subs" in use.
use v5.42;
use experimental 'class';
role R { }
class C :does(R) { }
my $o = C->new;
say $o does R + 1;
