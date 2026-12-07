use v5.42;
use experimental 'class';
class Label {
    field Maybe[Str] $label :param = undef;
    method show returns Str {
        my Maybe[Str] $l = $label;
        if (defined $l) { return $l }
        return "none";
    }
}
say Label->new(label => "x")->show;
