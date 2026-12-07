# D404: a handle is the system's own: a directory opened and read to its end, emptied, and removed.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
sub names($d) {
    opendir(my $dh, $d) or die "no $d\n";
    my @n = sort grep { $_ ne "." && $_ ne ".." && $_ ne "t" } readdir($dh);
    closedir($dh);
    return join(",", @n);
}
mkdir("d");
mk("d/a", "");
mk("d/b", "");
opendir(my $dh, "d") or die "no d\n";
my @all = readdir($dh);
say scalar(@all);
unlink("d/a");
unlink("d/b");
say rmdir("d");
my @more = readdir($dh);
say scalar(@more);
say closedir($dh);
say -d "d" ? "there" : "gone";
say defined(opendir($dh, "d")) ? "opened" : "undef";
