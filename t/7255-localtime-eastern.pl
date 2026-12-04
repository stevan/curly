# env: TZ=EST5EDT,M3.2.0,M11.1.0
# D408: a zone west of UTC that changes its clocks, by a POSIX rule: each side of both changes of 2026, and the first and last second.
use v5.42;
sub show($t) {
    my @p = localtime($t);
    say "$t: @p | ", scalar(localtime($t));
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
my @summer = localtime(1783000000);
my @winter = localtime(1800000000);
say "$summer[8] $winter[8]";
say scalar localtime 1783000000;
