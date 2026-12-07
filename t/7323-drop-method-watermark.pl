# kind: fault
# T700 with 17a: a method call is a call for the watermark too.
use v5.42;
use experimental 'class';
class Journal {
    field $name :param;
    field $n = 0;
    method add($line) {
        open(my $fh, ">>", $name) or die "no $name\n";
        print $fh "$line\n";
        $n++;
        return $n;
    }
}
my $log = Journal->new(name => "log.txt");
for my $i (1 .. 3) {
    {
        open(my $g, ">>", "log.txt") or die "no\n";
        print $g "loop $i\n";
    }
    $log->add("method $i");
}
