# kind: same
# shift and unshift move the start of an array, and not its values (D327,
# T792): a queue of a million drained with shift, which took minutes when
# every shift moved what was left; unshift in a loop; and every other way
# of changing an array after shift and unshift have left room before its
# values, and arrays collected with that room still there.
use v5.42;
my @q = (1 .. 1_000_000);
my $sum = 0;
while (@q) { $sum += shift @q; }
say "$sum ", scalar(@q);
my @u;
unshift @u, $_ for 1 .. 2000;
say "$u[0] $u[-1] ", scalar(@u);
my @m = (1 .. 10);
shift @m for 1 .. 3;
unshift @m, "a", "b";
push @m, "z";
say "@m";
shift @m for 1 .. 4;
unshift @m, 1 .. 20;
say scalar(@m), " $m[0] $m[19] $m[20] $m[-1]";
my @s = (5, 3, 9, 1, 7);
shift @s;
@s = sort { $a <=> $b } @s;
say "@s";
my @t = (1 .. 8);
shift @t; shift @t;
splice(@t, 1, 2, "x", "y", "w");
say "@t";
$#t = 2;
say "@t";
$#t = 6;
say scalar(@t), " ", join(",", map { $_ // "u" } @t);
my @r = (1 .. 5);
shift @r;
my $ref = \@r;
unshift $ref->@*, 0;
say "@r";
my @e = (1, 2);
shift @e; shift @e;
say scalar(@e), " [@e]";
unshift @e, 9;
push @e, 10;
say "@e";
my @f = (1 .. 6);
shift @f;
for my $x (@f) { print $x, " "; }
say "";
my @g = (1 .. 4);
shift @g;
@g = ();
unshift @g, "only";
say "@g";
my @h = map { [$_] } 1 .. 50;
my $acc = 0;
while (my $c = shift @h) { $acc += $c->[0]; unshift @h, [1] if $acc == 10; }
say $acc;
my @rv = (1 .. 6); shift @rv; @rv = reverse @rv; say "@rv";
my @j = (1 .. 5); shift @j; say join("-", @j[1 .. 3]), " ", $#j;
my $t = 0;
for my $i (1 .. 300) { my @x = (1 .. 20); shift @x; shift @x; unshift @x, $i; $t += $x[0] + $x[1] + $x[-1]; }
say $t;
