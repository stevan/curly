# D407, T981: a Num is cut down to the whole number below it; a string that is a number; an expression.
use v5.42;
say scalar(gmtime(1.9));
say scalar(gmtime(-1.9));
say scalar(gmtime(-0.5));
say scalar(gmtime(0.999));
say scalar(gmtime("86400"));
say scalar(gmtime("1e3"));
say scalar(gmtime(86400 * 365.25));
say scalar(gmtime(2 ** 31));
say scalar(gmtime(-(2 ** 31)));
say scalar(gmtime(1e10));
my $day = 86400;
say scalar(gmtime($day * 31 + 3600 * 5 + 61));
say scalar gmtime $day;
say scalar gmtime 0;
my @p = gmtime 1.5 + 1.5;
say "@p";
