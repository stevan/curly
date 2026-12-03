# Typed fields: a :param, a default, a reader and a writer (D365, T952).
use v5.42;
use experimental "class";
class Counter {
    field Int $count :param :reader = 0;
    field Str $name :param;
    field Maybe[Int] $limit :param :reader :writer = undef;
    field Num $rate = 1.5;
    method bump returns Int {
        $count++;
        return $count;
    }
    method scaled(Num $by) returns Num {
        return $count * $by * $rate;
    }
    method name returns Str {
        return $name;
    }
}
my $c = Counter->new(name => "c");
say $c->bump;
say $c->bump;
say $c->count;
say $c->scaled(2);
say $c->name;
say defined($c->limit) ? "limit" : "no limit";
$c->set_limit(9);
say $c->limit;
my $d = Counter->new(name => "d", count => 40, limit => 2);
say $d->bump, " ", $d->limit;
