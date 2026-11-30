# bench: port
# sizes: 40000 80000 160000
# grey-static's Stream (examples/grey-stream.pl), pulled: a log of SIZE
# lines made, parsed with a match, filtered, keyed and reduced to a total
# for each method and route. bench/grey-flow.pl does the same work pushed.
# classes: examples/grey-stream.pl
# with: bench/grey/logs.pl

# ---- the scenario
my $n = 0 + (shift(@ARGV) // 1000);
my $totals = Stream->range(1, $n)
    ->map(\&log_line)
    ->map(\&parse_line)
    ->grep(\&served)
    ->map(\&keyed)
    ->reduce({}, sub ($k, $acc) { tally($acc, $k) });
show_totals($totals);
