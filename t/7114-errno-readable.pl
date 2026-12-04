# D405, D273: $! may be read while the last call to set errno failed, and a call that works leaves it.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
sub why() {
    my $w = $!;
    return length($w) > 0 ? "why" : "none";
}
mkdir("d");
mk("d/f", "x");
say "rmdir: ", why() unless rmdir("d");
say "mkdir: ", why() unless mkdir("d");
say "unlink: ", why() unless unlink("nope");
say "rename: ", why() unless rename("nope", "x");
my $dh;
say "opendir: ", why() unless opendir($dh, "nope");
say "test: ", why() unless -e "nope";
say "size: ", why() unless defined(-s "nope");
my $first = "";
my $second = "";
unless (rmdir("nope")) {
    $first = "$!";
}
mkdir("e");
say -d "e" ? "made" : "not";
unlink("d/f");
rename("e", "g");
opendir($dh, ".") or die "no\n";
my @n = readdir($dh);
closedir($dh);
$second = "$!";
say $first eq $second ? "unmoved" : "moved";
unless (-e "d/nope/x") {
    my $third = "$!";
    say $third eq $first ? "the same reason" : "another reason";
}
unless (-e "d/f/x") {
    my $fourth = "$!";
    say $fourth eq $first ? "the same reason" : "another reason";
}
