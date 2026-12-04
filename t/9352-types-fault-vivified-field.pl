# kind: fault
# A field is written through as a variable is (T956).
use v5.42;
use experimental "class";
class Box {
    field Maybe[Str] $label :param = undef;
    method touch { $label->{k} = 1; return 1; }
}
my $box = Box->new;
say "before";
$box->touch;
say "after";
