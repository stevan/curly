# D409: the whole seconds; a Num cut; a statement alone; time after it.
use v5.42;
say sleep(0);
say sleep 0;
say sleep(0.9);
say sleep("0");
sleep(0);
sleep 0;
my $r = sleep(0) + 5;
say $r;
say sleep(0) ? "slept" : "none";
my $before = time;
my $slept = sleep(1);
say $slept >= 1 ? "a second" : "less";
say time - $before >= 1 ? "moved" : "still";
say time - $before == $slept ? "by what it gave" : "by more";
sleep 0 if 1;
say "done";
