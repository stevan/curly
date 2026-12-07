# T983: scalar(readdir) assigned in a while is tested for truth, by perl: the loop ends at the file called 0, wherever the system puts it.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
mkdir("z");
mk("z/0", "");
opendir(my $dh, "z") or die "no z\n";
my $name;
while ($name = scalar(readdir($dh))) {
}
say defined($name) ? "stopped at $name" : "the end";
closedir($dh);
