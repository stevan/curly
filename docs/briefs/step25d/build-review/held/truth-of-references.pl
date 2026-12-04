use v5.42;
sub f(Maybe[CodeRef] $c, Maybe[ArrayRef] $ar, Maybe[HashRef] $h, Maybe[ArrayRef[Int]] $ai, Maybe[HashRef[Str]] $hs) {
    my $r = "";
    if ($c) { my CodeRef $x = $c; $r .= "c" . $x->(); }
    if ($ar) { my ArrayRef $x = $ar; $r .= "a" . scalar(@$x); }
    $r .= "h" . scalar(keys %$h) if $h;
    if ($ai && $hs) { my ArrayRef[Int] $x = $ai; my HashRef[Str] $y = $hs; $r .= "t" . scalar(@$x); }
    return $r unless $ai;
    my ArrayRef[Int] $z = $ai;
    my Int @new = (1);
    $ai = \@new;
    return $r . "z" . scalar(@$z);
}
my Int @i = (1, 2); my Str %s = (a => "b");
say f(sub { 7 }, [], {}, \@i, \%s);
say f(undef, undef, undef, undef, undef);
say f(undef, [1], undef, \@i, undef);
