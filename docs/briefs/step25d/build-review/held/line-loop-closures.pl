use v5.42;
my @f;
my $g;
while (my Str $l = <STDIN>) {
    chomp $l;
    push @f, sub returns Str { return $l; };
    $g //= sub ($x) { $l = $x; return 1; };
}
$g->("changed");
say join ",", map { $_->() } @f;
while (defined(my Str $l = <STDIN>)) { }
