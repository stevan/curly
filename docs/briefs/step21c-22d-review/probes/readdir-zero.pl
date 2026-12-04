use v5.42;
# a directory whose one file is called 0: three names, ".", ".." and "0"
mkdir("z") or die "mkdir\n";
open(my $o, '>', "z/0") or die "open\n"; close($o);
my ($d, $f, $n, %h);
opendir($d, "z") or die; $n = 0; $n++ while $f = readdir($d);              say "modifier while: $n";
opendir($d, "z") or die; $n = 0; do { $n++ } while ($f = readdir($d));     say "do-while: $n";
opendir($d, "z") or die; $n = 0; while (1 && ($f = readdir($d))) { $n++ }  say "constant &&: $n";
opendir($d, "z") or die; $n = 0; while ($h{x} = readdir($d)) { $n++ }      say "element: $n";
opendir($d, "z") or die; $n = 0; for (; $f = readdir($d); ) { $n++ }       say "for(;;): $n";
opendir($d, "z") or die; $n = 0; while ($f = readdir($d), ) { $n++ }       say "trailing comma: $n";
opendir($d, "z") or die; $n = 0; while (readdir($d)) { $n++ }              say "bare (sets \$_): $n";
# tested for truth by perl, so they stop at "0" (how many they count turns on the system's order):
opendir($d, "z") or die; $n = 0; while ($f = scalar(readdir($d))) { $n++ } say "scalar(): ", $n < 3 ? "stopped early" : 3;
opendir($d, "z") or die; $n = 0; while (($f = readdir($d)) && 1) { $n++ }  say "&& 1: ", $n < 3 ? "stopped early" : 3;
closedir($d); unlink("z/0"); rmdir("z");
