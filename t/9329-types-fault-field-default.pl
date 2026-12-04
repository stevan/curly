# kind: fault
# A field's default is tested as the object is made.
use v5.42;
use experimental "class";
my $start = "zero";
class Counter {
    field Int $n = main::main_start();
}
sub main_start() { return 0.5; }
say "before";
Counter->new;
say "after";
