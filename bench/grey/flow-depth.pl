# bench: port
# sizes: 8 16 32
# grey-static's Flow (examples/grey-flow.pl), deep: 2000 values through a
# chain of SIZE operations, maps and greps by turns, each operation with
# its executor chained to the one before. The work is the values times the
# operations, so the growth says what one more operation costs.
# classes: examples/grey-flow.pl

# ---- the scenario
my $depth = 0 + (shift(@ARGV) // 4);
my $n = 2000;
my ($count, $sum) = (0, 0);
my $publisher = Flow::Publisher->new;
my $flow = Flow->from($publisher);
for my $d (1 .. $depth) {
    $flow = $d % 2
        ? $flow->map(sub ($x) { ($x * 31 + $d) % 1000003 })
        : $flow->grep(sub ($x) { $x % 1000 != $d });
}
$flow->to(sub ($x) { $count++; $sum = ($sum + $x) % 1000003 }, request_size => 10)->build;
for my $i (1 .. $n) {
    $publisher->submit($i);
    $publisher->start if $i % 100 == 0;
}
$publisher->close;
say "$depth operations: $count values, sum $sum";
