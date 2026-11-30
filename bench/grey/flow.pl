# bench: port
# sizes: 10000 20000 40000
# grey-static's Flow (examples/grey-flow.pl), pushed: bench/grey-stream.pl's
# work, a log of SIZE lines made, parsed, filtered, keyed and totalled,
# through a publisher, four operations and a subscriber, each with its
# executor; the lines are submitted in batches of 100, the executors run
# after each, as a producer would between reads.
# classes: examples/grey-flow.pl
# with: bench/grey/logs.pl

# ---- the scenario
my $n = 0 + (shift(@ARGV) // 1000);
my $totals = {};
my $publisher = Flow::Publisher->new;
Flow->from($publisher)
    ->map(\&log_line)
    ->map(\&parse_line)
    ->grep(\&served)
    ->map(\&keyed)
    ->to(sub ($k) { tally($totals, $k) }, request_size => 10)
    ->build;
for my $i (1 .. $n) {
    $publisher->submit($i);
    $publisher->start if $i % 100 == 0;
}
$publisher->close;
show_totals($totals);
