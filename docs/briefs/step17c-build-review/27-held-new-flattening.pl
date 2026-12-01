use v5.42;
use experimental 'class';
class Box :repr(SCALAR) { }
class Row :repr(ARRAY) { method all () { join ",", map { $_ // "u" } @$self } }
class Bag :repr(HASH) { method all () { join ",", map { "$_=" . ($self->{$_} // "u") } sort keys %$self } }
class Fn :repr(CODE) { }
sub none () { return }
sub two () { return (1, 2) }
sub one () { return "x" }
my @one = (42);
my @e = ();
my %h = (k => 'v');
say ${ Box->new(@one) };
say ${ Box->new(one()) };
say ${ Box->new(@e, 5, @e) };
say ${ Box->new(none(), 6) };
say Row->new(@one, two(), @e, none(), undef)->all;
say Row->new(%h)->all;
say Row->new(scalar(@one))->all;
say Bag->new(two())->all;
say Bag->new(%h, two())->all;
say Bag->new(a => undef, b => @e, 1, c => 1)->all;
my @subs = (sub { "s" });
say Fn->new(@subs)->();
say Fn->new($subs[0])->();
my $r = \@one;
my $bb = Box->new($r); my $in = $$bb; say $in->[0];
say Row->new(@$r, @$r)->all;
