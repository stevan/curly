# Step 21c: a log rotated: the old ones renamed up by one, the oldest removed, a new one written.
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
sub rotate($name, $keep) {
    unlink("$name.$keep");
    my $n = $keep - 1;
    while ($n >= 1) {
        rename("$name.$n", "$name." . ($n + 1)) if -e "$name.$n";
        $n--;
    }
    rename($name, "$name.1") if -e $name;
    return 1;
}
for my $day (1 .. 5) {
    rotate("log", 3);
    mk("log", "day $day\n");
    say "day $day: ", names(".");
}
for my $f ("log", "log.1", "log.2", "log.3") {
    open(my $in, "<", $f) or die "no $f\n";
    my $line = <$in>;
    close($in);
    print "$f: $line";
}
say -e "log.4" ? "kept too many" : "kept three";
