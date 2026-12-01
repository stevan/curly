use v5.42;
sub greet ($n) {
    my $s = "ab" x $n;      # the map is drawn here, inside greet(3)
    return length $s;
}
my @a = (1, "two", 3.5);
my $r = \@a;
say greet(3);
