# env: TZ=EST5EDT,M3.2.0,M11.1.0
# D408: localtime's string and its numbers, by where it stands, as gmtime's.
use v5.42;
my $s = localtime(0);
say $s;
my ($sec, $min, $hour) = localtime(3661);
say "$hour:$min:$sec";
say((localtime(0))[2]);
say "at " . localtime(86400);
my @l = (scalar(localtime(0)), scalar localtime(60));
say scalar(@l);
say join(",", localtime(1783000000));
sub parts($t) {
    return localtime($t);
}
my @p = parts(0);
say "@p";
