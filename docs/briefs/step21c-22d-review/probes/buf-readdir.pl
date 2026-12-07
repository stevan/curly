use v5.42;
mkdir("dir") or die;
sub w ($n) { open(my $o, '>', "dir/$n") or die; print {$o} "hi"; return; }
w("x"); w("y");
opendir(my $d, "dir") or die; my @n = sort(readdir($d)); closedir($d); say "@n";
for my $n (@n) { next if -d "dir/$n"; say "$n: ", -s "dir/$n"; }
