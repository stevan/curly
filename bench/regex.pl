# bench: micro
# sizes: 50000 100000 200000
# Pattern matching: lines of "name = value" matched with captures, a
# global match over each, and a failing match on most.
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
my @names = ("alpha", "beta", "gamma", "delta", "epsilon");
my ($sum, $hits, $words) = (0, 0, 0);
for my $i (1 .. $n) {
    my $line = $names[$i % 5] . "_" . $i . " = " . ($i * 7 % 1000) . " # note " . ($i % 13);
    my ($name, $value) = $line =~ /^(\w+)\s*=\s*(\d+)/;
    if (defined $value) {
        $sum += $value;
        $hits++ if $name =~ /^(?:beta|delta)_/;
    }
    my @w = ($line =~ /([a-z]+)/g);
    $words += @w;
    $hits += 100 if $line =~ /zzz\d/;
}
say "$sum $hits $words";
