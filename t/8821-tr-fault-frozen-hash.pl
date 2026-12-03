# kind: fault
# D80: a tr that changes an element of a hash a foreach is over by its values.
use v5.42;
my %h = (k => "a");
for my $v (values %h) {
    $h{k} =~ tr/a/b/;
}
