use v5.42;
use experimental 'class';
my $count = 14;
package R::Fn {
    sub count() {
        return $count;
    }
}
role R {
    field $rk = 9;
    method m($x) {
        $count = $count + $rk;
        return $count;
    }
    method through($x) {
        return R::Fn::count() + $rk + $x;
    }
}
