# kind: warns
# D405, T977: calls that work leave errno as it was: the unlink's 2, after a mkdir, a rename, a test, a readdir to the end and a closedir.
use v5.42;
unlink("nope");
mkdir("d") or die "mkdir\n";
rename("d", "e") or die "rename\n";
say -d "e" ? "e" : "none";
opendir(my $dh, "e") or die "opendir\n";
my @n = readdir($dh);
my $end = readdir($dh);
closedir($dh) or die "closedir\n";
rmdir("e") or die "rmdir\n";
die "stopped\n";
