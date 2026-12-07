# D407: the nine numbers and the string, of the epoch, a leap day, the turn of a century that is no leap year, the first and the last second there is.
use v5.42;
sub show($t) {
    my @p = gmtime($t);
    say "$t: @p | ", scalar(gmtime($t));
    return 1;
}
show(0);
show(1);
show(-1);
show(59);
show(60);
show(3599);
show(3600);
show(86399);
show(86400);
show(-86400);
show(951782400);
show(951868799);
show(951868800);
show(1078099199);
show(4107542400);
show(-2203891200);
show(1800000000);
show(1772953199);
show(1772953200);
show(1793512799);
show(1793512800);
show(253402300799);
show(-62167219200);
show(32503680000);
show(-30610224000);
show(1000000000);
show(2000000000);
show(4000000000);
