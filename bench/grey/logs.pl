# ---- bench/grey/logs.pl: the log that grey-stream and grey-flow both read,
# a line made from its number so that both see the same lines, and the
# steps of the pipeline, so that both do the same work.
my @METHODS  = qw(GET GET GET GET POST POST PUT DELETE);
my @ROUTES   = qw(users orders items health search carts);
my @STATUSES = (200, 200, 200, 200, 201, 204, 301, 304, 404, 500);

sub log_line ($i) {
    my $h = ($i * 2654435761) % 4294967296;
    my $method = $METHODS[$h % 8];
    my $route  = $ROUTES[($h >> 3) % 6];
    my $id     = ($h >> 6) % 1000;
    my $status = $STATUSES[($h >> 16) % 10];
    my $ms     = 1 + ($h >> 20) % 900;
    return "$method /$route/$id $status ${ms}ms";
}

# bend: $1 to $5 (D228): a match in a list gives what it captured
sub parse_line ($line) {
    my @fields = $line =~ /^(\w+) \/(\w+)\/(\d+) (\d+) (\d+)ms$/;
    return @fields ? \@fields : undef;
}

sub served ($r) { return $r->[3] < 500 }

sub keyed ($r) { return ["$r->[0] $r->[1]", $r->[4], $r->[3] >= 400 ? 1 : 0] }

sub tally ($totals, $k) {
    $totals->{$k->[0]} = [0, 0, 0] unless exists $totals->{$k->[0]};
    my $t = $totals->{$k->[0]};
    $t->[0]++;
    $t->[1] += $k->[1];
    $t->[2] += $k->[2];
    return $totals;
}

sub show_totals ($totals) {
    for my $k (sort keys $totals->%*) {
        my $t = $totals->{$k};
        printf "%-14s %7d %10d %6d %7.2f\n", $k, $t->[0], $t->[1], $t->[2], $t->[1] / $t->[0];
    }
}
