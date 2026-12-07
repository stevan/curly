use v5.42;
# an unclosed handle at a die: perl flushes at exit; then nothing reads. But -s inside a sub called after scope exit:
my $n;
{ open(my $o, '>', "a") or die; print {$o} "hello"; $n = -s "a"; }
say $n; say -s "a";
