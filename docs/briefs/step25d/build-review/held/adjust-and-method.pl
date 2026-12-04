use v5.42;
use experimental "class";
class K {
    field $f :param = 0;
    ADJUST {
        my Maybe[Int] $v = $f;
        return unless defined $v;
        my Int $n = $v;
        $v = undef;
        say "adjust $n";
    }
    method m(Maybe[Int] $p) {
        my Maybe[Int] $q = $p;
        $q //= 9;
        my Int $n = $q;
        return $n unless defined $p;
        return $p + $n;
    }
}
say K->new(f => 2)->m(undef), K->new->m(1);
