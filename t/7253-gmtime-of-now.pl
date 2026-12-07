# D407, D206: with no argument, of time: its shape, which is all a test can say of it.
use v5.42;
my @now = gmtime;
say scalar(@now);
my @too = gmtime();
say scalar(@too);
my $s = gmtime;
say length($s) >= 24 ? "a date" : "short";
my $u = gmtime();
say $u eq gmtime(time) ? "of time" : "of another time";
say $now[5] >= 126 ? "this century" : "long ago";
my @l = localtime;
say scalar(@l);
my $ls = localtime;
say length($ls) >= 24 ? "a date" : "short";
say scalar(localtime) eq localtime(time) ? "of time" : "of another time";
say scalar(gmtime) eq scalar(gmtime(time)) ? "of time" : "of another time";
