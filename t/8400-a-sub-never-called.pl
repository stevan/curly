# A sub, a method and an anonymous sub the program never calls: perl
# compiles them and says nothing, and so does the compiler, whose C has
# them all (t/run.sh fails a test whose compile says anything).
use v5.42;
use experimental 'class';

sub never_called ($x) { return $x + 1 }

class Unused {
    field $n :param;
    method also_never { return $n }
}

my $f = sub ($y) { return $y * 2 };
say "compiled: ", ref $f;
