# D403: 1 or 0; a directory is never unlinked (T979); rename over a file, of a directory, of nothing.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
sub show($w, $r) {
    say "$w: [", defined($r) ? $r : "undef", "]";
    return 1;
}
sub names($d) {
    opendir(my $dh, $d) or die "no $d\n";
    my @n = sort grep { $_ ne "." && $_ ne ".." && $_ ne "t" } readdir($dh);
    closedir($dh);
    return join(",", @n);
}
mk("a", "1");
mk("b", "22");
mkdir("d");
show("unlink", unlink("a"));
show("unlink again", unlink("a"));
show("unlink dir", unlink("d"));
show("unlink empty name", unlink(""));
show("dir still", -d "d");
show("rename", rename("b", "c"));
show("rename gone", rename("b", "c"));
mk("e", "333");
show("rename over", rename("e", "c"));
show("size", -s "c");
show("rename dir", rename("d", "dd"));
show("rename into", rename("c", "dd/c"));
show("rename same", rename("dd/c", "dd/c"));
show("rename onto dir", rename("dd/c", "dd"));
say names(".");
say names("dd");
my $n = unlink("dd/c") + unlink("dd/c") + unlink("nope");
say $n;
unlink("zzz");
say "statement";
for my $f ("p", "q") {
    mk($f, "x");
}
my $gone = 0;
for my $f ("p", "q", "r") {
    $gone += unlink($f);
}
say $gone;
