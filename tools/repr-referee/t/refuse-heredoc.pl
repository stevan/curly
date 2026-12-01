use v5.42;
use experimental "class";
# refuse: a heredoc
class A :repr(ARRAY) { method m { print <<~X;
  hi
  X
 } }
