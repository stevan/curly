# D401: a name is a string as open's is: a number, a path, a trailing slash, the empty name, . and ..
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
sub show($w, $r) {
    say "$w: [", defined($r) ? $r : "undef", "]";
    return 1;
}
mk("5", "x");
mkdir("d");
mk("d/in", "abc");
show("number", -e 5);
show("number s", -s 5);
show("path", -s "d/in");
show("dot path", -e "./d/./in");
show("up", -e "d/../5");
show("slash dir", -d "d/");
show("slash file", -e "5/");
show("under file", -e "5/x");
show("empty", -e "");
show("dot", -d ".");
show("dotdot", -d "..");
show("root", -d "/");
show("spaces", -e "no such file");
mk("with space", "y");
show("space", -f "with space");
