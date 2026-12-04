# A [ ... ] given to a method, or among the pairs of new, is at a typed place and is made with its stamp (D386, D382).
use v5.42;
use experimental "class";
class Bag {
    field ArrayRef[Int] $items :param;
    field HashRef[Str] $labels :param = {};
    field Int $limit :param //= 10;
    method count() returns Int { return scalar(@$items); }
    method add(ArrayRef[Int] $more) returns Int {
        push @$items, @$more;
        return scalar(@$items);
    }
    method label(Str $k, Str $v ||= "none") returns Str { $labels->{$k} = $v; return $v; }
    method limit() returns Int { return $limit; }
    sub of($class, ArrayRef[Int] $xs) returns Bag { my Bag $made = $class->new(items => $xs); return $made; }
}
my Bag $bag = Bag->new(items => [1, 2], labels => { a => "x" });
say $bag->count, " ", $bag->add([3, 4, 5]), " ", $bag->label("k", "v"), " ", $bag->label("z", 0);
my Bag $other = Bag->new("items", [7], limit => undef);
say $other->count, " ", $other->limit, " ", Bag->of([8, 9])->count;
my @more = (6);
say Bag->new(items => [@more])->add([map { $_ * 2 } @more]);
