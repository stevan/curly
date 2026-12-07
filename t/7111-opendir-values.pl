# D404: opendir gives 1 or undef; of nothing, of a file; again on a handle whose directory is open; the handle is a handle.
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
mk("f", "");
my $no;
say defined(opendir($no, "nope")) ? "opened" : "undef";
say defined($no) ? "a handle" : "no handle";
say ref($no);
my $file;
say opendir($file, "f") ? "opened" : "not";
opendir(my $dh, "d") or die "no d\n";
say ref($dh);
say $dh ? "true" : "false";
my $same = $dh;
say $same == $dh ? "same" : "other";
my $first = readdir($dh);
say opendir($dh, "d");
my @again = readdir($dh);
say scalar(@again);
mkdir("d/sub");
say opendir($dh, "d/sub") ? "moved" : "not";
my @here = sort(readdir($dh));
say scalar(@here);
closedir($dh);
if (opendir(my $t, "d")) {
    say "in the test";
    closedir($t);
}
unless (opendir(my $t, "nope")) {
    say "not in the test";
}
say names("d");
my %h = (dir => $dh);
opendir($dh, "d") or die "no d\n";
my @through = readdir($h{dir});
say scalar(@through);
closedir($h{dir});
