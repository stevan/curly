# A reference to a typed container: what is stored through it is held to the stamp too, and what fits goes in (D374).
use v5.42;
my Int @a = (1, 2);
my $r = \@a;
push @$r, 3;
$r->[5] = 6;
unshift @$r, 0;
say scalar(@a), " ", join(",", map { $_ // "-" } @a);
my Str %h;
my $hr = \%h;
$hr->{k} = "v";
$hr->{n} = 5;
say join ",", map { "$_=$h{$_}" } sort keys %h;
sub fill($list) {
    push @$list, 9;
    return scalar(@$list);
}
say fill(\@a);
my @plain = @a;
push @plain, "anything";
say scalar(@plain), " ", scalar(@a);
