use v5.42;
# readdir reads the directory as it is when it is first read, not as it was at opendir
mkdir("live") or die "mkdir\n";
opendir(my $h, "live") or die "opendir\n";
open(my $o, '>', "live/new") or die "open\n"; close($o);
my @n = sort(readdir($h)); say "@n";
closedir($h); unlink("live/new"); rmdir("live");
