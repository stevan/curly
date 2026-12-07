# Step 21c: a tree made, walked by a sub that calls itself, measured and removed.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
sub walk($dir, $depth) {
    opendir(my $dh, $dir) or die "cannot open $dir\n";
    my @names = sort grep { $_ ne "." && $_ ne ".." } readdir($dh);
    closedir($dh);
    my $total = 0;
    for my $n (@names) {
        my $path = "$dir/$n";
        if (-d $path) {
            say "  " x $depth, "$n/";
            $total += walk($path, $depth + 1);
        }
        else {
            my $size = -s $path;
            say "  " x $depth, "$n ($size)";
            $total += $size;
        }
    }
    return $total;
}
sub remove($dir) {
    opendir(my $dh, $dir) or die "cannot open $dir\n";
    my @names = grep { $_ ne "." && $_ ne ".." } readdir($dh);
    closedir($dh);
    my $n = 0;
    for my $name (@names) {
        my $path = "$dir/$name";
        if (-d $path) {
            $n += remove($path);
        }
        else {
            $n += unlink($path);
        }
    }
    rmdir($dir) or die "cannot remove $dir\n";
    return $n + 1;
}
mkdir("top") or die "no top\n";
mkdir("top/src");
mkdir("top/src/deep");
mkdir("top/empty");
mk("top/README", "read me\n");
mk("top/src/main.pl", "say 42;\n" x 3);
mk("top/src/deep/data", "x" x 100);
mk("top/src/deep/none", "");
say "total ", walk("top", 0);
say "removed ", remove("top");
say -e "top" ? "still there" : "gone";
