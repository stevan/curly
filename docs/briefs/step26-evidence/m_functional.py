M = [
 ('Predicate.test forgot to coerce to Bool',    'method test ($t) { return (!!$f->($t)); }', 'method test ($t) { return $f->($t); }', 'method test ($t) returns Bool { return (!!$f->($t)); }', 'method test ($t) returns Bool { return $f->($t); }'),
 ('Function.curry builds the wrong class',      'method curry    ($t) { Supplier ->new(', 'method curry    ($t) { Function ->new(', 'method curry    ($t) returns Supplier { Supplier ->new(', 'method curry    ($t) returns Supplier { Function ->new('),
 ('Predicate.not forgot the negation (logic)',  'method not      { __CLASS__->new( f => sub ($t) { return !(!!$f->($t)) } ) }', 'method not      { __CLASS__->new( f => sub ($t) { return (!!$f->($t)) } ) }', 'method not returns Predicate { __CLASS__->new( f => sub ($t) { return !(!!$f->($t)) } ) }', 'method not returns Predicate { __CLASS__->new( f => sub ($t) { return (!!$f->($t)) } ) }'),
 ('client: a Predicate where a Function goes',  'my $b5 = $b1->and_then(Function->new( f => sub ($x) { "THEN($x)" }));', 'my $b5 = $b1->and_then(Predicate->new( f => sub ($x) { "THEN($x)" }));', None, None),
 ('client: a bare callback for a Consumer',     'my $c2 = $c1->and_then(Consumer->new( f => $capture ));', 'my $c2 = $c1->and_then($capture);', None, None),
 ('client: a bare sub for a Predicate',         'my $p4 = $p1->and($p3);', 'my $p4 = $p1->and(sub { 1 });', None, None),
]
