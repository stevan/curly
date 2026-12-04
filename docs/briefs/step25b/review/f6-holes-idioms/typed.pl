use v5.42;
# Each of these stops under Q3 (a), at the line marked.
my Int @seen;
$seen[$_]++ for (3, 1, 3);                    # a histogram: faults at $seen[3]
my Int @memo;
sub fib($n) { return $n if $n < 2; my $got = $memo[$n]; return $got if defined $got; my $v = fib($n - 1) + fib($n - 2); $memo[$n] = $v; return $v; }
say fib(20);                                  # the first store is $memo[2]
my Bool @composite;
for my $i (2 .. 30) { next if $composite[$i]; for (my $j = $i * $i; $j <= 30; $j += $i) { $composite[$j] = true; } }
say join " ", grep { !$composite[$_] } 2 .. 30;   # the first store is $composite[4]
my Int @buf; $#buf = 7;                       # room made beforehand
say scalar(@buf), " ", join(",", map { $_ // 0 } @seen);
