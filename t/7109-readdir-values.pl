# D404: readdir gives the next name, undef at the end; every name left where a list is wanted; . and .. among them.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
mkdir("d");
mk("d/b", "");
mk("d/a", "");
mk("d/c c", "");
opendir(my $dh, "d") or die "no d\n";
my @all = readdir($dh);
say scalar(@all);
say join("|", sort @all);
my $end = readdir($dh);
say defined($end) ? "more" : "end";
my @none = readdir($dh);
say scalar(@none);
say closedir($dh);
opendir($dh, "d") or die "no d\n";
my @seen;
my $first = readdir($dh);
push @seen, $first;
my ($second, $third) = readdir($dh);
push @seen, $second, $third;
my @rest = readdir($dh);
push @seen, @rest;
say join("|", sort @seen);
closedir $dh;
opendir($dh, "d") or die "no d\n";
say join("|", sort(readdir($dh)));
closedir($dh);
opendir($dh, "d") or die "no d\n";
say join("|", sort grep { !-d "d/$_" } readdir($dh));
closedir($dh);
opendir($dh, "d") or die "no d\n";
my %is = map { ($_ => 1) } readdir($dh);
say join("|", sort keys %is);
closedir($dh);
opendir($dh, "d") or die "no d\n";
my $one = scalar(readdir($dh));
say length($one) > 0 ? "one" : "none";
for my $name (sort(readdir($dh))) {
    print "<$name>";
}
print "\n";
closedir($dh);
