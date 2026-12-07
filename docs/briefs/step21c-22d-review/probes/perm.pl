use v5.42;
for my $n ("f600", "f640", "f604", "f060", "f006", "f111", "f010", "f001", "d700", "d070", "d007", "d000", "f000", "f4755", "nope", "gfile", "ofile", "/etc/shadow", "/root", "/", "/dev/null", "/proc/1/environ", "sgfile") {
    my @r;
    for my $t ("r", "w", "x") {
        my $v = $t eq "r" ? -r $n : $t eq "w" ? -w $n : -x $n;
        push @r, "$t=" . (defined $v ? "[$v]" : "undef");
    }
    say "$n @r";
}
