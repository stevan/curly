# D402, D276: a size is asked once the file is closed, or its handle dropped, or while it is open for reading; -e -f -d of a file open for writing are the system's.
use v5.42;
open(my $f, ">", "a") or die "no\n";
print $f "hello";
say -e "a" ? "e" : "n";
say -f "a" ? "f" : "n";
say -d "a" ? "d" : "n";
say -r "a" ? "r" : "n";
close($f);
say -s "a";
open($f, ">>", "a") or die "no\n";
print $f " more";
close($f);
say -s "a";
open($f, "<", "a") or die "no\n";
say -s "a";
my $l = <$f>;
say -s "a";
say -z "a" ? "z" : "nz";
close($f);
sub drop() {
    open(my $g, ">", "b") or die "no\n";
    print $g "dropped\n";
    return 1;
}
drop();
say -s "b";
drop();
say -z "b" ? "z" : "nz";
open($f, ">", "a") or die "no\n";
close($f);
say -s "a";
say -z "a" ? "z" : "nz";
