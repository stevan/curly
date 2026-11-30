# bench: port
# sizes: 32 64 128
# grey-static's Flow (examples/grey-flow.pl), wide: SIZE publishers merged
# into one flow (Flow::Publishers->merge), each submitting 200 values in
# turn, the executors run after each round, as producers taking turns
# would; the merged values are mapped and totalled. The work is the
# publishers times the values, so the growth says what one more costs.
# classes: examples/grey-flow.pl

# ---- the scenario
my $width = 0 + (shift(@ARGV) // 4);
my $m = 200;
my ($count, $sum) = (0, 0);
my @publishers = map { Flow::Publisher->new } 1 .. $width;
Flow->from(Flow::Publishers->merge(@publishers))
    ->map(sub ($x) { ($x * 31) % 1000003 })
    ->to(sub ($x) { $count++; $sum = ($sum + $x) % 1000003 }, request_size => 10)
    ->build;
for my $i (1 .. $m) {
    for my $j (0 .. $width - 1) {
        $publishers[$j]->submit($j * $m + $i);
    }
    if ($i % 10 == 0) {
        $_->start for @publishers;
    }
}
$_->close for @publishers;
say "$width publishers: $count values, sum $sum";
