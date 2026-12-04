use v5.42;
sub nxt($q) { return shift @$q; }
sub f($q, Maybe[Int] $k) {
    my $r = "";
    if (defined(my Maybe[Int] $v = $k)) { my Int $n = $v; $r .= "a$n"; }
    elsif (defined($v = nxt($q))) { my Int $n = $v; $r .= "b$n"; }
    else { $r .= "c"; }
    while (defined(my Maybe[Int] $v = nxt($q))) { my Int $n = $v; $r .= "w$n"; $v = undef; }
    if (!defined(my Maybe[Int] $w = $k)) { $r .= "nw"; } else { my Int $n = $w; $r .= "w$n"; }
    unless (defined(my Maybe[Int] $u = $k)) { return $r . "!"; }
    return $r;
}
say f([1, 2, undef, 4], 5); say f([1, 2, undef, 4], undef); say f([], undef);
