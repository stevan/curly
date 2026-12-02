use v5.42;
package B;
my $x = "b";
my @list = (1);
sub show() {
    return $x . scalar(@list);
}
