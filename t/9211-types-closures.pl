# A closure reads and writes a typed variable by name (D370).
use v5.42;
sub counter(Int $start) {
    my Int $n = $start;
    return sub { $n += 1; return $n; };
}
my $next = counter(10);
say $next->();
say $next->();
my Int $total = 0;
my $add = sub (Int $k) { $total += $k; };
$add->(2);
$add->(3);
say $total;
my @subs;
for my Int $i (1 .. 2) {
    push @subs, sub { return $i * 10; };
}
say $subs[0]->(), " ", $subs[1]->();
