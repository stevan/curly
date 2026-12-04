use v5.42;
my Int %h = (a => 1);
my Int @a = (1, 2, 3);
my $s = "s";
$h{a} = $s;
$a[1] = $s;
my $which = $ARGV[0] // 0;
sub show(@v) { return "@v"; }
if ($which == 1) { my @v = @h{qw(a)}; say "hash slice: @v"; }
if ($which == 2) { my $v = delete $h{a}; say "delete: $v"; }
if ($which == 3) { for my $v ($h{a}) { say "foreach element: $v"; } }
if ($which == 4) { say "map: ", map { $_ } $h{a}; }
if ($which == 5) { my @v = @a[0, 1]; say "array slice: @v"; }
if ($which == 6) { my @v = splice(@a, 1, 1); say "splice: @v"; }
if ($which == 7) { my @v = delete @h{qw(a)}; say "delete slice: @v"; }
if ($which == 8) { my Int $x = delete($h{a}) // 0; say "typed delete: $x"; }
if ($which == 9) { say "elem: $h{a}"; }
if ($which == 10) { say "aelem: $a[1]"; }
if ($which == 11) { say "values: ", values %h; }
if ($which == 12) { say "flat: @a"; }
if ($which == 13) { say "call: ", show($h{a}); }
if ($which == 14) { my ($p, $q) = @a; say "list assign: $q"; }
if ($which == 15) { say "join: ", join(",", @a[1, 2]); }
if ($which == 16) { my @sorted = sort @a[0, 1]; say "sort of a slice: @sorted"; }
if ($which == 17) { for my $v (@a) { say "foreach: $v"; } }
if ($which == 18) { say "map: ", map { $_ } @a; }
if ($which == 19) { say "sort: ", sort @a; }
if ($which == 20) { say "reverse: ", reverse @a; }
if ($which == 21) { pop @a; my $v = pop @a; say "pop: $v"; }
if ($which == 22) { shift @a; my $v = shift @a; say "shift: $v"; }
if ($which == 23) { my @v = %h; say "pairs: @v"; }
if ($which == 24) { my $v = $a[1] // 0; say "defined-or: $v"; }
if ($which == 25) { $a[1] += 1; say "op=: done"; }
if ($which == 26) { my $r = \@a; my @v = $r->@[0, 1]; say "aref slice: @v"; }
if ($which == 27) { my $r = \%h; my @v = $r->@{qw(a)}; say "href slice: @v"; }
if ($which == 28) { for my $i (0 .. $#a) { say "indexed: $a[$i]"; } }
if ($which == 29) { my @b = @a; say "copied: @b"; }
if ($which == 30) { say "exists: ", exists $h{a} ? 1 : 0, " ", join(",", keys %h); }
