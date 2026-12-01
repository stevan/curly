use v5.42;
use experimental "class";
class Row:repr(ARRAY) { method n () { scalar @$self } }
say Row->new(1,2)->n;
