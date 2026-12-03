use v5.42;
my Str @names = ("ann", "");
my Int %age = (ann => 3);
my Str $name = $names[1] || "anon";
my Int $n = $age{bob} || 18;
say "$name $n";
