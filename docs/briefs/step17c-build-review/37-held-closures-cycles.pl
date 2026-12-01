use v5.42;
use experimental 'class';
class Row :repr(ARRAY) {
    method adder () { return sub ($x) { push @$self, $x; return scalar @$self } }
    method all () { join ",", map { ref($_) ? ref($_) : $_ } @$self }
}
class Bag :repr(HASH) {
    method hook () { $self->{me} = $self; $self->{cb} = sub { return $self->{n} // 0 }; return $self }
    method call () { $self->{cb}->() }
}
class Fn :repr(CODE) { }
my $r = Row->new(1);
my $add = $r->adder;
$add->(2) for 1 .. 3;
push @$r, $r;
say $r->all;
say $r->[-1][-1][0];
my @many;
for my $i (1 .. 200) {
    my $b1 = Bag->new(n => $i)->hook;
    push @many, $b1 if $i % 50 == 0;
}
say join ",", map { $_->call } @many;
say ref $many[0]{me}{me}{me};
my $f;
$f = Fn->new(sub ($n) { $n <= 0 ? 0 : 1 + $f->($n - 1) });
say $f->(50);
my $cnt = Row->new();
my $fn2 = Fn->new(sub { push @$cnt, scalar @$cnt; return $cnt });
say ref $fn2->(), " ", scalar(@$cnt);
