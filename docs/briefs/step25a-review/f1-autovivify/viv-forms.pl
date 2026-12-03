# The same through a parameter, a field, push, a hash, a scalar reference,
# and a returns sub handing on a "proven" Int.
use v5.42;
use experimental 'class';
sub count(Maybe[Int] $p) returns Int {
    push @$p, 1;
    my Int $n = $p // 0;
    return $n;
}
class Box {
    field Maybe[Str] $label :param = undef;
    method touch { $label->{k} = 1; return 1; }
    method label returns Str { my Str $s = $label // "none"; return $s; }
}
my Maybe[CodeRef] $code;
$$code = 5;
say ref($code);
my $box = Box->new;
$box->touch;
say ref($box->label);
say ref(count(undef));
