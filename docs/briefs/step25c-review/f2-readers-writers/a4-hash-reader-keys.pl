use v5.42;
use experimental "class";
class Bag { field Int %h :reader; ADJUST { $h{k} = 1 } }
my Bag $b1 = Bag->new;
for my Int $v ($b1->h) { say "v is $v" }
