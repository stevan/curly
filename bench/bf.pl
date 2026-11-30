# bench: macro
# sizes: 4 8 16
# An interpreter's dispatch loop: a Brainfuck program with nested loops,
# its brackets matched first, run the size times on a fresh tape.
use v5.42;

sub compile ($src) {
    my @code = grep { index("+-<>[].,", $_) >= 0 } map { substr($src, $_, 1) } 0 .. length($src) - 1;
    my (@jump, @stack);
    for my $i (0 .. $#code) {
        if ($code[$i] eq '[') {
            push @stack, $i;
        } elsif ($code[$i] eq ']') {
            my $open = pop @stack;
            $jump[$open] = $i;
            $jump[$i] = $open;
        }
    }
    return (\@code, \@jump);
}

sub run ($code, $jump) {
    my @tape = (0) x 64;
    my ($ip, $dp, $steps, $out) = (0, 0, 0, 0);
    my $end = scalar($code->@*);
    while ($ip < $end) {
        $steps++;
        my $op = $code->[$ip];
        if    ($op eq '+') { $tape[$dp] = ($tape[$dp] + 1) % 256 }
        elsif ($op eq '-') { $tape[$dp] = ($tape[$dp] + 255) % 256 }
        elsif ($op eq '>') { $dp++ }
        elsif ($op eq '<') { $dp-- }
        elsif ($op eq '.') { $out = ($out * 31 + $tape[$dp]) % 1000003 }
        elsif ($op eq '[') { $ip = $jump->[$ip] if $tape[$dp] == 0 }
        elsif ($op eq ']') { $ip = $jump->[$ip] if $tape[$dp] != 0 }
        $ip++;
    }
    return ($out, $steps);
}

# Three nested counters of 40, and a cell printed on each inner turn.
my $src = '++++++++++++++++++++++++++++++++++++++++[>++++++++++++++++++++++++++++++++++++++++'
        . '[>++++++++++++++++++++++++++++++++++++++++[>+.<-]<-]<-]';
my ($code, $jump) = compile($src);
my $n = 0 + (shift(@ARGV) // 1);
my ($sum, $steps) = (0, 0);
for my $i (1 .. $n) {
    my ($o, $s) = run($code, $jump);
    $sum = ($sum + $o) % 1000003;
    $steps += $s;
}
say "$n runs, $steps steps, $sum";
