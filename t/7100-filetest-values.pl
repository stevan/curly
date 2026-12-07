# D401: each test of a file, an empty file, a directory and nothing: 1, the empty string, undef; -s the size, 0 for none (T978).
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
mk("a.txt", "hello\n");
mk("empty", "");
mkdir("d");
show("e a.txt", -e "a.txt");
show("e empty", -e "empty");
show("e d", -e "d");
show("e nope", -e "nope");
show("f a.txt", -f "a.txt");
show("f empty", -f "empty");
show("f d", -f "d");
show("f nope", -f "nope");
show("d a.txt", -d "a.txt");
show("d empty", -d "empty");
show("d d", -d "d");
show("d nope", -d "nope");
show("s a.txt", -s "a.txt");
show("s empty", -s "empty");
show("s d", -s "d");
show("s nope", -s "nope");
show("z a.txt", -z "a.txt");
show("z empty", -z "empty");
show("z d", -z "d");
show("z nope", -z "nope");
show("r a.txt", -r "a.txt");
show("r empty", -r "empty");
show("r d", -r "d");
show("r nope", -r "nope");
show("w a.txt", -w "a.txt");
show("w empty", -w "empty");
show("w d", -w "d");
show("w nope", -w "nope");
show("x a.txt", -x "a.txt");
show("x empty", -x "empty");
show("x d", -x "d");
show("x nope", -x "nope");
