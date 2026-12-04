# kind: refused
# The write $m =~ s/3/4/; before the read (D368, D394). The read is not narrowed.
use v5.42;
sub take(Str $x) { say "took $x"; return 1; }
sub go(Maybe[Str] $m, $c) {
    if (defined $m) {
    $m =~ s/3/4/;
    take($m);
    }
    return "end";
}
say go("3", 0);
