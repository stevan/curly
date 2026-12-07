# D403: 1 or 0; a directory in one that is not there, over one that is, over a file; a mode; rmdir of one that holds something.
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
show("mkdir", mkdir("d"));
show("again", mkdir("d"));
show("deep", mkdir("q/r"));
show("inside", mkdir("d/e"));
show("mode", mkdir("m", 0o700));
show("mode 0", mkdir("z", 0));
show("slash", mkdir("s/"));
mk("f", "x");
show("over file", mkdir("f"));
show("under file", mkdir("f/g"));
show("is dir", -d "d/e");
show("rmdir full", rmdir("d"));
show("rmdir file", rmdir("f"));
show("rmdir gone", rmdir("nope"));
show("rmdir inner", rmdir("d/e"));
show("rmdir", rmdir("d"));
show("rmdir z", rmdir("z"));
say names(".");
mkdir("u");
mk("u/x", "1");
say rmdir("u") ? "went" : "stays";
unlink("u/x");
say rmdir("u") ? "went" : "stays";
my $made = mkdir("k") && mkdir("k/l") && mkdir("k/l/m");
say $made;
say -d "k/l/m" ? "deep" : "no";
