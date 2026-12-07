# D402: unlink and rename of a file that is open are the system's, as in perl: what is written goes where the handle is.
use v5.42;
sub names($d) {
    opendir(my $dh, $d) or die "no $d\n";
    my @n = sort grep { $_ ne "." && $_ ne ".." && $_ ne "t" } readdir($dh);
    closedir($dh);
    return join(",", @n);
}
open(my $f, ">", "a") or die "no\n";
print $f "hello";
unlink("a");
say -e "a" ? "e" : "gone";
print $f " more";
close($f);
say -e "a" ? "e" : "gone";
open($f, ">", "b") or die "no\n";
print $f "hello";
rename("b", "c");
print $f " more";
close($f);
say -s "c";
open($f, "<", "c") or die "no\n";
unlink("c");
my $l = <$f>;
say $l;
close($f);
say names(".");
sub drop() {
    open(my $g, ">", "d") or die "no\n";
    print $g "dropped\n";
    return 1;
}
drop();
rename("d", "e");
open(my $h, "<", "e") or die "no\n";
my $got = <$h>;
print $got;
close($h);
