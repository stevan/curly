# D404, D212, T982: a while's test that is a readdir assigned is tested with defined: a file may be called 0.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
mkdir("z");
mk("z/0", "");
mk("z/1", "");
opendir(my $dh, "z") or die "no z\n";
my @got;
while (my $n = readdir($dh)) {
    push @got, $n;
}
say join("|", sort @got);
closedir($dh);
opendir($dh, "z") or die "no z\n";
my $name;
my $count = 0;
while ($name = readdir($dh)) {
    $count++;
}
say $count;
closedir($dh);
opendir($dh, "z") or die "no z\n";
$count = 0;
while (defined(my $n = readdir($dh))) {
    $count++;
}
say $count;
closedir($dh);
opendir($dh, "z") or die "no z\n";
$count = 0;
do {
    $count++;
} while ($name = readdir($dh));
say $count;
closedir($dh);
opendir($dh, "z") or die "no z\n";
my @plain;
while (my $n = readdir($dh)) {
    next if $n eq "." || $n eq "..";
    push @plain, $n;
}
say join("|", sort @plain);
closedir($dh);
