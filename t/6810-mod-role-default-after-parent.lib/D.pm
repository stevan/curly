use v5.42;
use experimental 'class';
my $count = 14;
role D {
    field $rk = $count;
    method m {
        return $rk;
    }
}
