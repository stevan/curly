use v5.42;
my $s = "axbxc";
my $n = 0;
for my $i (1 .. 3) {
    $s =~ s/x/++$n == 2 and last/ge;
}
say "[$s] $n";
