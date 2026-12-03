# D354: an element, a hash element, through references, the scalar through a reference, a captured variable.
use v5.42;
my @a = ("ab", "cd");
my $n = ($a[1] =~ tr/c/z/);
say "@a $n";
my %h = (k => "xyz");
$h{k} =~ tr/xyz/XYZ/;
say $h{k};
my $d = {k => ["abc"], h => {x => "q"}};
$d->{k}[0] =~ tr{a-c}{A-C};
$d->{h}{x} =~ tr/q/Q/;
say "$d->{k}[0] $d->{h}{x}";
my $s = "low";
my $r = \$s;
$$r =~ tr/a-z/A-Z/;
say $s;
$r->$* =~ tr/A-Z/a-z/;
say $s;
my $w = "word";
my $up = sub () {
    return $w =~ tr/a-z/A-Z/;
};
say $up->(), " $w";
