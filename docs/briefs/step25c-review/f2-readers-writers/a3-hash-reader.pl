use v5.42;
use experimental "class";
class Bag { field Str %h :reader; ADJUST { $h{k} = "v" } }
my Bag $b1 = Bag->new;
my (Str $k, Str $v) = $b1->h;
say "$k $v";
my Str @l = $b1->h; say "@l";
