use v5.42;
sub f(CodeRef[Int] $cb) { return 1 }
say f(sub { 1 });
