use v5.42;
use Loop;
for my $i (1 .. 3) {
    say "Body $i";
    Loop::stop();
}
say "Body done";
