use v5.42;
my %h = (name => "Ada", age => 36, lang => "en");
delete $h{age};
say scalar(keys %h), " ", $h{lang};
