use v5.42;
use experimental 'class';
class Supplier :repr(CODE) { }
class Consumer :repr(CODE) { }
sub named () { return "named" }
my $k = sub { return "constant" };
my $n = \&named;
my $s1 = Supplier->new($k);
my $c1 = Consumer->new($k);
my $s2 = Supplier->new($n);
my $c2 = Consumer->new($s1);
say join " ", ref $k, ref $n, ref $s1, ref $c1, ref $s2, ref $c2;
say join " ", $s1->(), $c1->(), $s2->(), $c2->();
say $s1 == $c1 ? "same" : "diff";
say $c2 == $s1 ? "same" : "diff";
my @subs = map { sub { return "loop" } } 1 .. 2;
say $subs[0] == $subs[1] ? "one sub" : "two subs";
my @inst = map { Supplier->new($k) } 1 .. 2;
say $inst[0] == $inst[1] ? "one instance" : "two instances";
