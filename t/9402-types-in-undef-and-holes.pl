# An element of a typed container is of its type or undef: a hole, OP= of one that is not there, undef stored (D375, T957, T962).
use v5.42;
my Int @seen;
$seen[$_]++ for (3, 1, 3);
say scalar(@seen), " ", join(",", map { $_ // 0 } @seen);
my Int @memo;
$memo[5] = 8;
$#memo = 7;
say scalar(@memo), " ", defined($memo[0]) ? "defined" : "undef";
my Bool @composite;
$composite[4] = true;
my @unset = grep { !$_ } @composite[2 .. 4];
say scalar(@unset);
my Int @a = (1, 2);
$a[0] = undef;
push @a, undef;
say scalar(@a), " ", defined($a[0]) ? "defined" : "undef";
sub risky { die "no\n" }
my Int %count;
try { $count{k} += risky(); } catch ($e) { }
say exists $count{k} ? "k is there" : "k is not there", " and ", defined($count{k}) ? "defined" : "undef";
$count{k}++;
say $count{k};
