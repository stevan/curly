use v5.42;
use experimental 'class';
package Early;
say defined(k()) ? "set" : "undef";
my $k = 7;
say k();
say Thing->new->name;
sub k() {
    return $k;
}
class Thing {
    method name {
        return "thing";
    }
}
