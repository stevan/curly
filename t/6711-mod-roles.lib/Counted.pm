use v5.42;
use experimental 'class';
use Helper;
my $count = 100;
role Counted {
    field $start = $count;
    method tick {
        $count = $count + 1;
        return $count;
    }
    method where {
        return __PACKAGE__ . " " . __FILE__ . " " . __LINE__;
    }
    method help {
        return Helper::name();
    }
    method start {
        return $start;
    }
}
