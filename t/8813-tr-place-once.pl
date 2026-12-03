# T928: the place is worked out once, before the tr: its index and the calls in it.
use v5.42;
my @a = ("a", "a");
my $i = 0;
$a[$i++] =~ tr/a/b/;
say "@a $i";
my $calls = 0;
sub at () {
    $calls++;
    return 1;
}
my @b = ("x", "x");
$b[at()] =~ tr/x/y/;
say "@b $calls";
my %h = (a => "q");
my $k = "a";
$h{$k} =~ tr/q/Q/;
say $h{a};
