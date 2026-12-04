# A Maybe[T] is a T where a test for defined guards it: a block, an else, a modifier, an arm, the right side of && (D393, D394).
use v5.42;
sub show(Int $n) returns Str { return "<$n>"; }
sub every_way(Maybe[Int] $m, Maybe[Int] $k) returns Str {
    my Str $out = "";
    if (defined $m) { my Int $n = $m; $out .= show($n); }
    unless (!defined $m) { $out .= show($m); }
    if (!defined($m)) { $out .= "-"; } elsif (defined $k) { $out .= show($m + $k); } else { $out .= show($m); }
    $out .= show($m) if defined $m;
    $out .= show($k) unless !defined $k;
    $out .= defined($k) ? show($k) : "?";
    $out .= "both" if defined($m) && defined($k) && show($m) eq show($k);
    my Int $sum = (defined $m && defined $k) ? $m + $k : 0;
    my Int $either = !defined($m) || !defined($k) ? -1 : $m * $k;
    return "$out $sum $either";
}
say every_way(1, 2);
say every_way(3, undef);
say every_way(undef, 4);
say every_way(undef, undef);
