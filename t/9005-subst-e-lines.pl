# D353, T936: an /e replacement in brackets over several lines, with a comment and braces of its own.
use v5.42;
my %h = (a => 1);
my $s = "xa";
$s =~ s{(a)}{
    # the next number
    $h{$1} + 1
}ge;
say $s;
my $t = "x";
$t =~ s{x}{ "a{}" }e;
say $t;
my $u = "2 3";
$u =~ s{(\d)}
    {$1 * $1}ge;
say $u;
