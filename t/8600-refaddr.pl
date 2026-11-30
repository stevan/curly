# file: data.txt=a\n
# refaddr (D324): a whole number for every kind of reference, the same for
# two references to one thing and only then, as == has it; undef for what
# is no reference. The number itself is the machine's, and is not printed.
use v5.42;
use experimental 'class';

class P { field $n :param :reader = 0; }
my $x = 1;
my @a = (1, 2);
my %h = (k => 1);
my $p = P->new;
my $f = sub ($y) { $x + $y };
sub g { return 1 }
open(my $fh, '<', 'data.txt') or die "no data.txt\n";

for my $v (undef, 5, 2.5, "str", "", "0") {
    say defined(refaddr($v)) ? "defined" : "undef";
}
for my $v ([], {}, \$x, \@a, \%h, $p, $f, \&g, $fh) {
    say ref($v) || 'none', " ", refaddr($v) =~ /^[1-9][0-9]*$/ ? "a whole number" : "not a number";
}

my $r = \@a;
my $s = $r;
say refaddr($r) == refaddr($s) ? "same" : "differ";
say refaddr($r) == refaddr(\@a) ? "same" : "differ";
say refaddr(\$x) == refaddr(\$x) ? "same" : "differ";
say refaddr(\&g) == refaddr(\&g) ? "same" : "differ";
say refaddr($p) == refaddr($p) ? "same" : "differ";
say refaddr(\@a) == refaddr(\%h) ? "same" : "differ";
my $q = P->new;
say refaddr($p) == refaddr($q) ? "same" : "differ";
say refaddr $r == refaddr $s ? "a named unary operator" : "a list operator";

# A set of objects by refaddr, as grey-static's Executor keeps one.
my @objs = (P->new(n => 1), P->new(n => 2), P->new(n => 3));
my %seen;
$seen{refaddr($_)}++ for @objs, $objs[1];
say join " ", map { $seen{refaddr($_)} } @objs;
say scalar(keys %seen);
