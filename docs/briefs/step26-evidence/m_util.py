M = [
 ('Result.success uses truthiness not defined', 'method success { defined $ok    }', 'method success { $ok }', 'method success returns Bool { defined $ok    }', 'method success returns Bool { $ok }'),
 ('Result.failure hands back the raw error',    'method failure { defined $error }', 'method failure { $error }', 'method failure returns Bool { defined $error }', 'method failure returns Bool { $error }'),
 ('Option.map hands back a bare value',         'method map ($f) { defined $some ? Option->new(some => $f->($some)) : Option->new }', 'method map ($f) { defined $some ? $f->($some) : Option->new }', 'method map (CodeRef $f) returns Option { defined $some ? Option->new(some => $f->($some)) : Option->new }', 'method map (CodeRef $f) returns Option { defined $some ? $f->($some) : Option->new }'),
 ('client: a value where a callback goes',      'my $r3 = divide(1, 2)->map(sub ($x) { $x * 10 });', 'my $r3 = divide(1, 2)->map(10);', 'my Result $r3 = divide(1, 2)->map(sub ($x) { $x * 10 });', 'my Result $r3 = divide(1, 2)->map(10);'),
 ('client: a word where a number goes',         'for my $r (divide(10, 4), divide(1, 0)) {', 'for my $r (divide("ten", 4), divide(1, 0)) {', 'for my Result $r (divide(10, 4), divide(1, 0)) {', 'for my Result $r (divide("ten", 4), divide(1, 0)) {'),
 ('client: bare value for an Option',           'say $o->to_string, ": map ", $o->map(sub ($v) { $v * 2 })->to_string,', 'say $o->to_string, ": map ", $o->map(sub ($v) { $v * 2 }),', None, None),
]
