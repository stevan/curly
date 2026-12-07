# Step 22d: dates a program writes: ISO 8601 from the numbers, the day of the week, days between two times, the days of a month.
use v5.42;
my @DAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday");
sub iso($t) {
    my ($sec, $min, $hour, $mday, $mon, $year) = gmtime($t);
    return sprintf("%04d-%02d-%02dT%02d:%02d:%02dZ", $year + 1900, $mon + 1, $mday, $hour, $min, $sec);
}
sub weekday($t) {
    return $DAYS[(gmtime($t))[6]];
}
sub days_between($from, $to) {
    return floor(($to - $from) / 86400);
}
for my $t (0, 951827696, 1800000000, 4102444799) {
    say iso($t), " ", weekday($t);
}
say days_between(0, 1800000000);
say days_between(1800000000, 0);
say ceil((1800000000 - 951827696) / 86400 / 7), " weeks";
my $t = 1798761600;
my @month;
while ((gmtime($t))[4] == 0) {
    push @month, (gmtime($t))[3];
    $t += 86400;
}
say scalar(@month), " days: $month[0] to $month[-1]";
my ($y, $yday) = (gmtime(1800000000))[5, 7];
say "day ", $yday + 1, " of ", $y + 1900;
