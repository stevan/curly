# kind: fault
# A method's write to a field is tested where it is.
use v5.42;
use experimental "class";
class Box {
    field Int $n = 0;
    method put($v) {
        $n = $v;
        return $n;
    }
}
my $b1 = Box->new;
say $b1->put(4);
$b1->put([]);
say "after";
