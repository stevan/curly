use v5.42;
use experimental 'class';
class Stack :repr(ARRAY) {
    method items () { return @$self }
    method all () { @$self }
    method anon () { return [@$self] }
}
class Rec :repr(HASH) {
    method pairs () { return %$self }
    method all () { %$self }
}
my $s = Stack->new(3, 1, 2);
my @x = $s->items;
say ref \@x;
push @x, 9;
say scalar @$s;
my @y = $s->all;
say ref \@y;
push @y, 9;
say scalar @$s;
my $r = [ $s->items ];
say ref $r;
my $z = [ @$s ];
say ref $z;
my @w = @$s;
say ref \@w;
push @w, 1; say scalar @$s;
my $h = Rec->new(a => 1);
my %c = $h->pairs;
say ref \%c;
$c{b} = 2; say join ",", sort keys %$h;
my %d = $h->all;
say ref \%d;
my %e = %$h;
say ref \%e;
my $hr = { %$h };
say ref $hr;
my $sub = sub { return @$s };
my @v = $sub->();
say ref \@v;
my @m = map { $_ } @$s;
say ref \@m;
my @g = grep { 1 } @$s;
say ref \@g;
my @rv = reverse @$s;
say ref \@rv;
my ($first, @rest) = @$s;
say ref \@rest;
