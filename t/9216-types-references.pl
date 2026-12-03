# ArrayRef, HashRef and CodeRef say what a reference is, and nothing of what is in it (D366).
use v5.42;
my @a = (1, 2);
my %h = (k => "v");
sub named() { return "named"; }
my ArrayRef $r = [3, 4, 5];
my ArrayRef $ra = \@a;
my HashRef $s = { a => 1 };
my HashRef $rh = \%h;
my CodeRef $c = sub { return "anon"; };
my CodeRef $n = \&named;
my Maybe[CodeRef] $none;
sub apply(CodeRef $f, ArrayRef $list) returns ArrayRef {
    return [map { $f->($_) } @$list];
}
say scalar(@$r), " ", scalar(@$ra), " ", $s->{a}, " ", $rh->{k};
say $c->(), " ", $n->();
say defined($none) ? "code" : "no code";
my ArrayRef $doubled = apply(sub ($v) { $v * 2 }, $r);
say "@$doubled";
