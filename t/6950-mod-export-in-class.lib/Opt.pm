use v5.42;
use experimental 'class';
class Opt {
    field $v :param;
    sub some :export ($class, $v) {
        return $class->new(v => $v);
    }
}
1;
