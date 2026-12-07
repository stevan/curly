# D407: its string where one value is wanted, its numbers where a list is.
use v5.42;
my $s = gmtime(0);
say $s;
my @l = gmtime(0);
say scalar(@l);
my ($sec, $min, $hour, $mday, $mon, $year, $wday, $yday, $isdst) = gmtime(951827696);
say "$year $mon $mday $hour $min $sec $wday $yday $isdst";
my ($only) = gmtime(59);
say $only;
say((gmtime(0))[5]);
say join("-", (gmtime(951827696))[5, 4, 3]);
say "at " . gmtime(0);
say gmtime(0) . " exactly";
my %h = (when => scalar(gmtime(0)), n => 1);
say $h{when};
my @two = (scalar(gmtime(0)), scalar gmtime(60));
say scalar(@two);
say for gmtime(3661);
say join(",", gmtime(3661));
say join(",", map { $_ * 2 } gmtime(3661));
my $r = [gmtime(0)];
say scalar(@$r);
say length(gmtime(0));
say gmtime(0) eq "Thu Jan  1 00:00:00 1970" ? "eq" : "ne";
say gmtime(0) ? "true" : "false";
my $t = 0 ? gmtime(0) : gmtime(86400);
say $t;
sub parts($t) {
    return gmtime($t);
}
my @p = parts(86400);
say "@p";
sub text($t) {
    return scalar(gmtime($t));
}
my $text = text(86400);
say $text;
