# bench: macro
# sizes: 30000 60000 120000
# Word frequencies, the most Perl of tasks: lines of generated text,
# split into lowercase words by a global match, counted in a hash, and
# the commonest printed by count and then by word.
use v5.42;

my $n = 0 + (shift(@ARGV) // 100);
my @vocab = qw(the quick brown fox jumps over lazy dog and runs far away
    from home while a cat sleeps in warm sun near old red barn by river);
my $x = 99;
my %count;
my $total = 0;
for my $i (1 .. $n) {
    my @w;
    for my $j (1 .. 8) {
        $x = ($x * 1103515245 + 12345) % 2147483648;
        my $k = int($x / 65536) % @vocab;
        push @w, $j == 1 ? ucfirst($vocab[$k]) : $vocab[$k];
    }
    my $line = join(" ", @w) . ". Line $i, again!";
    for my $word ($line =~ /([A-Za-z]+)/g) {
        $count{lc $word}++;
        $total++;
    }
}
my @top = sort { $count{$b} <=> $count{$a} || $a cmp $b } keys %count;
say "$total words, ", scalar(@top), " different";
say "$_ $count{$_}" for @top[0 .. 4];
