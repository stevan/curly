use v5.42;
my @keep = (1, 2);           # 2
push @keep, "ab" x 2;        # 3
my $s   = "cd" x 2;          # 4
my $old = "ef" x 2;          # 5
$old = undef;                # 6
my $c = [];                  # 7
push @$c, $c;                # 8   a cycle
$c = undef;                  # 9   nothing reaches it now
my $r = [ \@keep ];          # 10
say scalar(@keep), " $s ", scalar(@{$r->[0]});   # 11: f[5] = rt_array_new(cx)
