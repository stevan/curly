# A container made anew each time its scope is entered is stamped each time; a copy has no stamp; a container with a reference type holds references (D374, D379).
use v5.42;
for my $pass (1, 2) {
    my Int @a;
    push @a, $pass, $pass * 2;
    my @copy = @a;
    push @copy, "x";
    say "@a | @copy";
}
sub make() {
    my Int @fresh = (1);
    return \@fresh;
}
my $one = make();
my $two = make();
push @$one, 2;
say scalar(@$one), " ", scalar(@$two);
my ArrayRef @rows = ([1, 2], [3]);
$rows[2][0] = "anything";
push @{ $rows[0] }, "x";
say scalar(@rows), " ", scalar(@{ $rows[0] });
my HashRef %by;
$by{k}{deep} = 1;
my CodeRef @subs = (sub { 1 }, sub { 2 });
say join ",", sort keys %by;
say $subs[1]->();
