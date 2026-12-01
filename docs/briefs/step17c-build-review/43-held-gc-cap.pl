use v5.42;
use experimental 'class';
class Node :repr(HASH) { method link ($o) { $self->{next} = $o; $o->{prev} = $self; return } }
class Fn :repr(CODE) { }
class Row :repr(ARRAY) { }
my $total = 0;
for my $i (1 .. 200000) {
    my $a1 = Node->new(id => $i);
    my $a2 = Node->new(id => -$i);
    $a1->link($a2);
    my $r = Row->new($a1, $a2);
    push @$r, $r;
    my $f;
    $f = Fn->new(sub { $total += $r->[0]{id}; return $f });
    $f->();
}
say $total;
