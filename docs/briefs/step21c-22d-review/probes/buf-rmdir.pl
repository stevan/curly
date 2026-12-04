use v5.42;
mkdir("dir") or die;
sub w { open(my $o, '>', "dir/x") or die; print {$o} "hi"; return; }
w();
unlink("dir/x") or die "unlink: $!";
say rmdir("dir") ? "rmdir ok" : "rmdir failed";
mkdir("dir") or die;
open(my $o, '>', "dir/y") or die; print {$o} "hi";
say unlink("dir/y"); say rmdir("dir") ? "rmdir ok" : "rmdir failed"; say -e "dir" ? "there" : "gone";
close($o);
