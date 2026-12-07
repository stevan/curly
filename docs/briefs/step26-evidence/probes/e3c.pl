use v5.42;
use experimental 'class';
class Label {
    field Maybe[Str] $label :param = undef;
    method show returns Str {
        if (defined $label) { my Str $s = $label; return $s }
        return "none";
    }
}
say Label->new(label => "x")->show;
