# kind: fault
# D409: 2^31 seconds, sixty-eight years; perl sleeps.
use v5.42;
say sleep(2 ** 31);
