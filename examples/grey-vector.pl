# grey-static's numeric classes: Vector, a tensor of one dimension, with its tests, from stevan/grey-static
# (a2f7ad5), lib/grey/static/datatypes/numeric/ (Tensor, Scalar, Vector,
# Matrix and Tensor::Ops), and t/grey/static/05-datatypes/ (100-vector).
# The classes are grey-static's text but for the bends (D8), each marked
# "bend:" and recorded in examples/BENDS.md, "grey-static's numeric
# classes": overloading is left out, so the tests of the operators are too;
# the lexical subs and Tensor::Ops are subs of the program; List::Util's
# reduce and POSIX's floor and ceil are written out; @$x is $x->@* (D108,
# 30 places, not marked); the Error class is the port's own. Its class methods (Tensor->initialize, Matrix->eye and the
# rest) are as written (D323). The tests are turned into calls of a small
# Test::More of the program's, by docs/briefs/grey-numeric-tests.py; each
# check prints what it saw, and perl's run is the expected output.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
use experimental 'class';

# bend: grey::static::error's Error class is not ported (Stevan: not
# wanted); the port's own has the one class method the classes call
class Error {
    sub throw ($class, %opts) { die "$opts{message}: $opts{hint}\n" }
}

class Tensor {
    # --------------------------------------------------------------------------
    # Overloads
    # --------------------------------------------------------------------------
    # NOTE: these might get annoying, might wanna remove the,
    # --------------------------------------------------------------------------
    # bend: use overload (...) left out: overloading is cut; the methods add,
    # sub, mul and the rest say each operator

    # --------------------------------------------------------------------------
    # bend: the useful lexical subs are subs of the program, after the class
    # (my sub, D160), called by their whole names here (D178)
    # --------------------------------------------------------------------------

    # --------------------------------------------------------------------------
    # Internal ND Array
    # --------------------------------------------------------------------------

    field $data  :param :reader;
    field $shape :param :reader;

    field @strides :reader;

    ADJUST {
        $data    = $data->get if $data isa Scalar;
        $shape   = [ map { $_ isa Scalar ? $_->get : $_ } $shape->@* ];
        @strides = main::tensor_calculate_strides($shape);
        $data    = main::tensor_allocate_data_array($shape, $data); # unless ref $data eq 'ARRAY';
        Error->throw(
            message => "Invalid data size for Tensor",
            hint => "Expected " . $self->size . " elements, got " . scalar($data->@*)
        ) if scalar $data->@* != $self->size;
    }

    method DUMP {
        return +{
            data    => $data,
            shape   => $shape,
            strides => \@strides,
        }
    }

    # --------------------------------------------------------------------------
    # Access to the internal data array
    # --------------------------------------------------------------------------

    method to_list { return $data->@* }

    method index_data_array ($index) {
        Error->throw(
            message => "Tensor index out of bounds",
            hint => "Index $index is outside valid range [0, " . ($self->size - 1) . "]"
        ) unless ($index >= 0 && $index < $self->size);
        return $data->[ $index ];
    }

    method slice_data_array (@indices) {
        foreach (@indices) {
            Error->throw(
                message => "Tensor index out of bounds",
                hint => "Index $_ is outside valid range [0, " . ($self->size - 1) . "]"
            ) unless ($_ >= 0 && $_ < $self->size);
        }
        return $data->@[ @indices ]
    }

    method map_data_array ($f) {
        # bend: the elements taken into a my first: $f may be any sub a reference
        # can be to, and some change the array a map walks (D77, D163)
        my @items = $data->@*;
        [ map { $f->($_) } @items ]
    }

    method zip_data_arrays ($f, $other) {
        $other = $other->get if $other isa Scalar;

        return [
            map { $f->( $data->[$_], $other ) } 0 .. ($self->size - 1)
        ] if !blessed $other;

        return [
            map { $f->( $data->[$_], $other->data->[$_] ) } 0 .. ($self->size - 1)
        ]
    }

    method reduce_data_array ($f, $initial=undef) {
        # bend: List::Util's reduce (step 18)
        my @list = (($initial // ()), $data->@*);
        my $acc = shift(@list);
        $acc = $f->($acc, $_) foreach @list;
        return $acc;
    }

    # --------------------------------------------------------------------------
    # Rank, Total size and index <-> coords conversions
    # --------------------------------------------------------------------------

    method rank { scalar $shape->@* }
    method size { main::tensor_calculate_size($shape) }

    method index  (@indicies) {
        die "The number of indicies must match the rank got(".(scalar @indicies).") expected(".$self->rank.")" if $self->rank != scalar @indicies; # bend: one line, as it was two (D150)
        return main::tensor_indicies_to_flat(\@indicies, \@strides)
    }

    method dim_index (@indicies) {
        die "The number of indicies must be less than the rank got(".(scalar @indicies).") expected(".$self->rank.")" if $self->rank < scalar @indicies; # bend: one line, as it was two (D150)

        my $dim   = $#indicies;
        my $start = main::tensor_indicies_to_flat(\@indicies, \@strides);
        my $end   = $start + $strides[ $dim ] - 1;

        return ($start .. $end)
    }

    # --------------------------------------------------------------------------
    # Abstract Constructors & Methods
    # --------------------------------------------------------------------------

    sub initialize ($class, $shape, $initial) {
        return $class->new( shape => [ ref $shape ? $shape->@* : $shape ], data => $initial )
    }

    sub construct ($class, $shape, $f) {
        my $rank = scalar $shape->@*;
        my $size = main::tensor_calculate_size($shape);

        my @new = (0) x $size;
        if ($rank == 1) {
            $new[$_] = $f->( $_ ) foreach 0 .. $#new;
        }
        elsif ($rank == 2) {
            my ($rows, $cols) = $shape->@*;
            my $i = 0;
            for (my $x = 0; $x < $rows; $x++) {
                for (my $y = 0; $y < $cols; $y++) {
                    $new[$i++] = $f->( $x, $y )
                }
            }
        }
        else {
            my @strides = reverse main::tensor_calculate_strides($shape);
            foreach my $i ( 0 .. ($size - 1) ) {
                $new[$i] = $f->( map { int($i / $_) } @strides );
            }
        }

        return $class->initialize( $shape, \@new );
    }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    sub ones  ($class, $shape) { $class->initialize($shape, 1) }
    sub zeros ($class, $shape) { $class->initialize($shape, 0) }

    sub sequence ($class, $shape, $start) {
        my $size = main::tensor_calculate_size($shape);
        $class->initialize([ $shape->@* ], [ $start .. ($start + ($size - 1)) ]);
    }

    sub random ($class, $shape, $min=0, $max=1) {
        my $size = main::tensor_calculate_size($shape);
        my $range = $max - $min;
        $class->initialize([ ref $shape ? $shape->@* : $shape ], [ map { $min + rand($range) } 1 .. $size ]);
    }

    sub randn ($class, $shape, $mean=0, $stddev=1) {
        # Box-Muller transform for normal distribution
        my $size = main::tensor_calculate_size($shape);
        my @values;
        for (my $i = 0; $i < $size; $i += 2) {
            my $u1 = rand();
            my $u2 = rand();
            my $r = sqrt(-2 * log($u1));
            my $theta = 2 * 3.14159265358979 * $u2;
            push @values, $mean + $stddev * $r * cos($theta);
            push @values, $mean + $stddev * $r * sin($theta) if $i + 1 < $size;
        }
        $class->initialize([ ref $shape ? $shape->@* : $shape ], [ @values[0 .. $size - 1] ]);
    }

    # --------------------------------------------------------------------------
    # Element Access
    # --------------------------------------------------------------------------

    method at (@coords) { $self->index_data_array( $self->index(@coords) ) }

    method dim_at (@coords) { $self->slice_data_array( $self->dim_index(@coords) ) }

    # --------------------------------------------------------------------------
    # Scalar Values
    # --------------------------------------------------------------------------

    method sum  { $self->reduce_data_array(\&main::ops_add, 0) }
    method mean { $self->sum / $self->size }

    method min_value { $self->reduce_data_array(\&main::ops_min) }
    method max_value { $self->reduce_data_array(\&main::ops_max) }

    # --------------------------------------------------------------------------
    # Operations
    # --------------------------------------------------------------------------

    method unary_op ($f) {
        __CLASS__->initialize($shape, $self->map_data_array($f))
    }

    method binary_op ($f, $other) {
        __CLASS__->initialize($shape, $self->zip_data_arrays($f, $other))
    }

    # --------------------------------------------------------------------------
    # In-Place Operations (FAST - no object creation)
    # --------------------------------------------------------------------------

    method add_inplace ($other) {
        # $self += $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] += $other_data->[$i];
            }
        } else {
            # Scalar addition
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] += $other;
            }
        }
        return $self;
    }

    method sub_inplace ($other) {
        # $self -= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] -= $other_data->[$i];
            }
        } else {
            # Scalar subtraction
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] -= $other;
            }
        }
        return $self;
    }

    method mul_inplace ($other) {
        # $self *= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] *= $other_data->[$i];
            }
        } else {
            # Scalar multiplication
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] *= $other;
            }
        }
        return $self;
    }

    method div_inplace ($other) {
        # $self /= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] /= $other_data->[$i];
            }
        } else {
            # Scalar division
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] /= $other;
            }
        }
        return $self;
    }

    ## -------------------------------------------------------------------------
    ## Math operations
    ## -------------------------------------------------------------------------

    # unary
    method neg  { $self->unary_op(\&main::ops_neg) }
    method abs  { $self->unary_op(\&main::ops_abs) }
    method exp  { $self->unary_op(\&main::ops_exp) }
    method log  { $self->unary_op(\&main::ops_log) }
    method sqrt { $self->unary_op(\&main::ops_sqrt) }

    # binary
    method add ($other) { $self->binary_op(\&main::ops_add, $other) }
    method sub ($other) { $self->binary_op(\&main::ops_sub, $other) }
    method mul ($other) { $self->binary_op(\&main::ops_mul, $other) }
    method div ($other) { $self->binary_op(\&main::ops_div, $other) }
    method mod ($other) { $self->binary_op(\&main::ops_mod, $other) }
    method pow ($other) { $self->binary_op(\&main::ops_pow, $other) }

    ## -------------------------------------------------------------------------
    ## Comparison Operations
    ## -------------------------------------------------------------------------

    # binary
    method eq  ($other) { $self->binary_op(\&main::ops_eq,  $other) }
    method ne  ($other) { $self->binary_op(\&main::ops_ne,  $other) }
    method lt  ($other) { $self->binary_op(\&main::ops_lt,  $other) }
    method le  ($other) { $self->binary_op(\&main::ops_le,  $other) }
    method gt  ($other) { $self->binary_op(\&main::ops_gt,  $other) }
    method ge  ($other) { $self->binary_op(\&main::ops_ge,  $other) }
    method cmp ($other) { $self->binary_op(\&main::ops_cmp, $other) }

    ## -------------------------------------------------------------------------
    ## Logical Operations
    ## -------------------------------------------------------------------------

    method not { $self->unary_op(\&main::ops_not) }
    method and ($other) { $self->binary_op(\&main::ops_and, $other) }
    method or  ($other) { $self->binary_op(\&main::ops_or, $other)  }

    ## -------------------------------------------------------------------------
    ## Numerical Operations
    ## -------------------------------------------------------------------------

    # unary
    method trunc { $self->unary_op(\&main::ops_trunc) }
    method fract { $self->unary_op(\&main::ops_fract) }

    method round_down { $self->unary_op(\&main::ops_round_down) }
    method round_up   { $self->unary_op(\&main::ops_round_up) }

    method clamp ($min, $max) {
        $self->unary_op(sub ($n) { main::ops_clamp($min, $max, $n) })
    }

    # binary
    method min ($other) { $self->binary_op(\&main::ops_min, $other) }
    method max ($other) { $self->binary_op(\&main::ops_max, $other) }

    ## -------------------------------------------------------------------------
    ## Activation Functions
    ## -------------------------------------------------------------------------

    method sigmoid {
        # sigmoid(x) = 1 / (1 + exp(-x))
        my $one = __CLASS__->ones($self->shape);
        return $one->div($one->add($self->neg->exp));
    }

    method relu {
        # ReLU(x) = max(0, x)
        return $self->max(0);
    }

    method tanh {
        # tanh(x) = (exp(x) - exp(-x)) / (exp(x) + exp(-x))
        my $exp_pos = $self->exp;
        my $exp_neg = $self->neg->exp;
        return $exp_pos->sub($exp_neg)->div($exp_pos->add($exp_neg));
    }

    method softmax {
        # softmax(x) = exp(x) / sum(exp(x))
        # Subtract max for numerical stability
        my $x_shifted = $self->sub($self->max_value);
        my $exp_x = $x_shifted->exp;
        return $exp_x->div($exp_x->sum);
    }

    ## -------------------------------------------------------------------------

    method to_string {
        my @to_draw = @strides;
        my $stride  = pop @to_draw;
        my $step    = pop @to_draw;

        unshift @to_draw => scalar $data->@*;

        say "rank    : ", $self->rank;
        say "shape   : ", join ', ' => $shape->@*;
        say "strides : ", join ', ' => @strides;
        #say "to_draw : ", join ', ' => @to_draw;
        if (defined $step) {
            say "stride  : ${stride}";
            say "step    : ${step}";
        }

        my @out;
        if ($self->rank == 1) {
            @out = '[ '.join(' ', map { sprintf('%3s', $_) } $data->@*).' ]';
        }
        else {
            for (my $i = 0; $i < scalar $data->@*; $i += $step ) {
                push @out => join '' =>
                    (map {
                        ($i == 0)
                            ? '╭─'
                        : (($i + $step) >= scalar $data->@*)
                            ? '╰─'
                        : ($i % $_) == 0
                            ? '╭─'
                        : (($i + $step) % $_)
                            ? '│ '
                            : '╰─';
                    } @to_draw),
                    '[ '.join(' ', map { sprintf('%3s', $_) } $data->@[ $i .. ($i + ($step - 1)) ]).' ]'
                    #' = ('.(join ', ' => $i .. ($i + $stride)).') : step='.$to_draw[-1];
            }
        }

        return join "\n" => @out;
    }
}




class Scalar :isa(Tensor) {
    # bend: use overload ('0+' => 'get', 'bool' => ...) left out: overloading
    # is cut, and ->get says it

    sub initialize ($class, @args) {
        my ($shape, $value) = @args == 1 ? ([1], $args[0]) : @args;
        return $class->new(shape => $shape, data => $value);
    }

    method rank { 0 }

    method get { $self->data->[0] }

    method to_string { sprintf '(%d)' => $self->get }
}


class Vector :isa(Tensor) {
    # --------------------------------------------------------------------------
    # Vector specific methods
    # --------------------------------------------------------------------------

    method index_of ($value) {
        my $i = 0;
        while ($i < $self->size) {
            return $i if $self->at( $i ) == $value;
            $i++;
        }
        return -1;
    }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    # bend: the parameters $a and $b renamed (D55)
    sub concat ($class, $v1, $v2) {
        return $class->initialize(($v1->size + $v2->size), [ $v1->to_list, $v2->to_list ])
    }

    # --------------------------------------------------------------------------
    # Matrix multiplication
    # --------------------------------------------------------------------------

    method matrix_multiply ($other) {
        # OPTIMIZED: Direct array manipulation
        # Vector (n) × Matrix (n×p) = Vector (p)
        my $n = $self->size;
        my $p = $other->cols;

        my $vec_data = $self->data;
        my $mat_data = $other->data;

        my @result;

        # For each output element (column in matrix)
        for (my $j = 0; $j < $p; $j++) {
            my $sum = 0;
            # Dot product of vector with column j of matrix
            for (my $i = 0; $i < $n; $i++) {
                # Matrix is row-major: M[i,j] = mat_data[i * p + j]
                $sum += $vec_data->[$i] * $mat_data->[$i * $p + $j];
            }
            push @result, $sum;
        }

        return Vector->initialize($p, \@result);
    }

    # --------------------------------------------------------------------------
    # Reductions (scalar results)
    # --------------------------------------------------------------------------

    method min_value { $self->reduce_data_array(\&main::ops_min) }
    method max_value { $self->reduce_data_array(\&main::ops_max) }

    method dot_product ($other) {
        my $i = 0;
        return $self->reduce_data_array(sub ($acc, $x) { $acc + ($x * $other->at($i++)) }, 0)
    }

    # --------------------------------------------------------------------------

    method to_string (@) { return '<' . join(' ', $self->to_list) . '>' }
}


class Matrix :isa(Tensor) {
    # --------------------------------------------------------------------------
    # Accessors
    # --------------------------------------------------------------------------

    method rows { $self->shape->[0] }
    method cols { $self->shape->[1] }

    method height { $self->rows - 1 }
    method width  { $self->cols - 1 }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    # Building from others _____________________________________________________

    # bend: the parameters $a and $b renamed (D55)
    sub concat ($class, $m1, $m2) {
        die "Rows must be equal to concat (".($m1->rows).") != (".($m1->rows).")" unless $m1->rows == $m2->rows; # bend: one line, as it was two (D150)
        my @shape = ($m1->rows, $m1->cols + $m2->cols);
        return $class->construct(
            \@shape,
            sub ($x, $y) {
                ($y < $m1->cols) ? $m1->at($x, $y) : $m2->at($x, ($y - $m1->cols));
            }
        )
    }

    # bend: the parameters $a and $b renamed (D55)
    sub stack ($class, $m1, $m2) {
        die "Cols must be equal to stack (".($m1->cols).") != (".($m1->cols).")" unless $m1->cols == $m2->cols; # bend: one line, as it was two (D150)
        my @shape = ($m1->rows + $m2->rows, $m1->cols);
        return $class->construct(
            \@shape,
            sub ($x, $y) {
                ($x < $m1->rows) ? $m1->at($x, $y) : $m2->at(($x - $m1->rows), $y);
            }
        )
    }

    # Misc. Matrix Types _______________________________________________________

    sub square ($class, $size, $initial=0) {
        $class->initialize([ $size, $size ], $initial)
    }

    # bend: the list of the map in eye in brackets, a comma in its block (D113)
    sub eye ($class, $size) {
        return $class->initialize(
            [ $size, $size ],
            [ map { ((0) x ($_ - 1), 1, (0) x ($size - $_)) } 1 .. $size ]
        )
    }

    sub diagonal ($class, $vector) {
        my $size = $vector->size;

        my @new = (0) x ($size * $size);
        for (my $x = 0; $x < $size; $x++) {
            $new[$x * $size + $x] = $vector->at($x);
        }

        return $class->initialize( [ $size, $size ], \@new );
    }

    # --------------------------------------------------------------------------
    # Index calculators
    # --------------------------------------------------------------------------

    method row_indices ($x) {
        die "Coord out of bounds x(${x})" if $x > $self->height;
        return $self->index( $x, 0 ) .. $self->index( $x, $self->width )
    }

    method col_indices ($y) {
        die "Coord out of bounds x(${y})" if $y > $self->width;
        return map { $self->index( $_, $y ) } 0 .. $self->height;
    }

    # --------------------------------------------------------------------------
    # Accessing Elements & Groups of Elements
    # --------------------------------------------------------------------------

    method row_at ($x) { $self->slice_data_array( $self->row_indices($x) ) }
    method col_at ($y) { $self->slice_data_array( $self->col_indices($y) ) }

    # TODO:
    # - some way of accessing the main diagonal
    #   - or with an offset
    # - getting a random rectangle
    # - getting a quadrant

    # --------------------------------------------------------------------------
    # Accessing Row/Col as Vectors
    # --------------------------------------------------------------------------

    method row_vector_at ($x) {
        return Vector->initialize($self->cols, [ $self->row_at($x) ]);
    }

    method col_vector_at ($y) {
        return Vector->initialize($self->rows, [ $self->col_at($y) ]);
    }

    # --------------------------------------------------------------------------
    # Moving elements
    # --------------------------------------------------------------------------

    # API IDEA:
    # The $wrap arg default is false, but if true, the
    # - shift_cols( $by, $wrap ) where $by is + (go right), and - (go left)
    # - shift_rows( $by, $wrap ) where $by is + (go down), and - (go up)
    # - shift( $by, $direction ) where $dir = N,S,E,W along with NE, NW, etc.

    # rename to shift_cols
    method shift_horz ($by) {
        $by = -$by;

        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) {
                return ($self->slice_data_array( $x * $self->cols + ($y + $by) ))[0] # bend: a slice where one value is wanted (D18)
                    if ($y + $by) >= 0 && $y < ($self->cols - $by);
                return 0;
            }
        )
    }

    # TODO:
    # - add shift_vert
    # - or add shift( $dir, $by ) where $dir = N,S,E,W along with NE, NW, etc.
    #      - could represent the entire shift with a 3x3

    # FIXME: this is a poor name, fix it ...
    method copy_row ($from, $to) {
        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) {
                return $self->at($from, $y) if $x == $to;
                return $self->at($x, $y);
            }
        )
    }

    # TODO:
    # - copy_column
    # - probably some others, can't think of any specific ones atm.

    # --------------------------------------------------------------------------
    # Matrix Transpose
    # --------------------------------------------------------------------------

    method transpose {
        # OPTIMIZED: Direct array manipulation
        my $rows = $self->rows;
        my $cols = $self->cols;

        my $data = $self->data;
        my @result;

        # Transpose: result[j,i] = original[i,j]
        for (my $j = 0; $j < $cols; $j++) {
            for (my $i = 0; $i < $rows; $i++) {
                # Original[i,j] in row-major = data[i * cols + j]
                $result[$j * $rows + $i] = $data->[$i * $cols + $j];
            }
        }

        return __CLASS__->initialize([$cols, $rows], \@result);
    }

    # --------------------------------------------------------------------------
    # Matrix Multiplication
    # --------------------------------------------------------------------------

    method matrix_multiply ($other) {
        # Matrix × Vector: Matrix (m×n) × Vector (n) = Vector (m)
        # OPTIMIZED: Direct array manipulation
        if ($other isa Vector) {
            my $rows = $self->rows;
            my $cols = $self->cols;

            my $mat_data = $self->data;
            my $vec_data = $other->data;

            my @result;

            for (my $r = 0; $r < $rows; $r++) {
                my $sum = 0;
                my $row_start = $r * $cols;
                for (my $c = 0; $c < $cols; $c++) {
                    $sum += $mat_data->[$row_start + $c] * $vec_data->[$c];
                }
                push @result, $sum;
            }

            return Vector->initialize($rows, \@result);
        }

        # Matrix × Matrix: Matrix (m×n) × Matrix (n×p) = Matrix (m×p)
        # OPTIMIZED: Direct array manipulation
        my $m = $self->rows;
        my $n = $self->cols;
        my $p = $other->cols;

        my $a_data = $self->data;
        my $b_data = $other->data;

        my @result;

        for (my $i = 0; $i < $m; $i++) {
            for (my $j = 0; $j < $p; $j++) {
                my $sum = 0;
                my $a_row_start = $i * $n;
                for (my $k = 0; $k < $n; $k++) {
                    # A[i,k] * B[k,j]
                    $sum += $a_data->[$a_row_start + $k] * $b_data->[$k * $p + $j];
                }
                push @result, $sum;
            }
        }

        return __CLASS__->initialize([$m, $p], \@result);
    }

    # --------------------------------------------------------------------------
    # Specialized version of Tensor's binary_op to handle the edge case
    # --------------------------------------------------------------------------

    method binary_op ($f, $other) {
        # FIXME: do this better, is it really a special case?
        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) { $f->( $self->at($x, $y), $other->at($y) ) }
        ) if $other isa Vector;

        # Call parent's binary_op from Tensor class
        return $self->SUPER::binary_op($f, $other); # bend: Tensor::binary_op($self, ...) (T411)
    }

    # --------------------------------------------------------------------------

    method to_string (@) {
        my @out;
        for (my $x = 0; $x < $self->rows; $x++) {
            push @out =>
                join ' ' =>
                    map { sprintf('%3s', $_) }
                        $self->slice_data_array( $self->row_indices( $x ) );
        }
        return join "\n" => @out;
    }
}

# The lexical subs of Tensor.
sub tensor_calculate_size ($shape) {
    return $shape unless ref $shape;
    my $size = 1;               # bend: reduce { $a * $b } 1, @$shape (step 18)
    $size *= $_ foreach $shape->@*;
    return $size;
}

sub tensor_calculate_strides ($shape) {
    return $shape unless ref $shape;
    my @strides;
    my $stride = 1;
    for (my $i = $shape->@* - 1; $i >= 0; $i-- ) {
        $strides[$i] = $stride;
        $stride *= $shape->[$i];
    }
    return @strides;
}

sub tensor_allocate_data_array ($shape, $initial) {
    # we want to own this, always
    return [ $initial->@* ] if ref $initial eq 'ARRAY';
    return [ ($initial) x tensor_calculate_size($shape) ]
}

sub tensor_indicies_to_flat ($indicies, $strides) {
    my $flat = 0;               # bend: reduce { $a + $b * $strides->[ $dim++ ] } 0, @$indicies
    my $dim = 0;
    $flat += $_ * $strides->[ $dim++ ] foreach $indicies->@*;
    return $flat;
}

# bend: package Tensor::Ops { sub add ... } (package, step 18): subs of the
# program, each ops_NAME, passed as \&main::ops_NAME
## -------------------------------------------------------------------------
## Math operations
## -------------------------------------------------------------------------

# unary
sub ops_neg ($n)     { -$n }
sub ops_abs ($n)     { abs($n) }
sub ops_exp ($n)     { exp($n) }
sub ops_log ($n)     { log($n) }
sub ops_sqrt ($n)    { sqrt($n) }

# binary
sub ops_add ($n, $m) { $n + $m }
sub ops_sub ($n, $m) { $n - $m }
sub ops_mul ($n, $m) { $n * $m }
sub ops_div ($n, $m) { $n / $m }
sub ops_mod ($n, $m) { $n % $m }
sub ops_pow ($n, $m) { $n ** $m }

## -------------------------------------------------------------------------
## Comparison Operations
## -------------------------------------------------------------------------

# binary
sub ops_eq  ($n, $m) { $n == $m ? 1 : 0 }
sub ops_ne  ($n, $m) { $n != $m ? 1 : 0 }
sub ops_lt  ($n, $m) { $n <  $m ? 1 : 0 }
sub ops_le  ($n, $m) { $n <= $m ? 1 : 0 }
sub ops_gt  ($n, $m) { $n >  $m ? 1 : 0 }
sub ops_ge  ($n, $m) { $n >= $m ? 1 : 0 }

# binary
sub ops_cmp ($n, $m) { $n <=> $m }

## -------------------------------------------------------------------------
## Logical Operations
## -------------------------------------------------------------------------

sub ops_not ($n) { !$n ? 1 : 0 }
sub ops_and ($n, $m) { $n && $m ? 1 : 0 }
sub ops_or  ($n, $m) { $n || $m ? 1 : 0 }

## -------------------------------------------------------------------------
## Numerical Operations
## -------------------------------------------------------------------------

# unary
sub ops_trunc ($n) { int($n) }
sub ops_fract ($n) { int($n) - $n }

sub ops_round_down ($n) { my $i = int($n); return $i > $n ? $i - 1 : $i } # bend: POSIX floor (22d)
sub ops_round_up   ($n) { my $i = int($n); return $i < $n ? $i + 1 : $i } # bend: POSIX ceil (22d)

# binary
sub ops_min ($n, $m) { $n < $m ? $n : $m }
sub ops_max ($n, $m) { $n > $m ? $n : $m }

# ternary
sub ops_clamp ($min, $max, $n) { ops_max($min, ops_min($n, $max)) }

# ---- Test::More, the part the tests use, in the language: each check
# prints what it saw, so that the program's output, which perl writes,
# holds the values and not only whether they passed. Test::Exception's
# throws_ok prints the message it caught; its pattern waits for step 20.
my $tests = 0;
my %parent = (Scalar => 'Tensor', Vector => 'Tensor', Matrix => 'Tensor');

sub shown ($x) {
    return 'undef' unless defined $x;
    return '[' . join(', ', map { shown($_) } $x->@*) . ']' if ref $x eq 'ARRAY';
    return ref $x if ref $x;
    return "'$x'";
}

sub report ($ok, $name, $saw) {
    $tests++;
    say(($ok ? 'ok' : 'not ok') . " $tests - $name: $saw");
    return $ok;
}

sub ok ($got, $name = '') { return report($got ? 1 : 0, $name, $got ? 'true' : 'false') }

sub is ($got, $want, $name = '') {
    my $same = defined $got && defined $want ? $got eq $want : !defined $got && !defined $want;
    return report($same, $name, shown($got));
}

sub same_deeply ($x, $y) {
    return !defined $y unless defined $x;
    return 0 unless defined $y;
    if (ref $x eq 'ARRAY') {
        return 0 unless ref $y eq 'ARRAY' && scalar($x->@*) == scalar($y->@*);
        for my $i (0 .. $x->$#*) {
            return 0 unless same_deeply($x->[$i], $y->[$i]);
        }
        return 1;
    }
    return 0 if ref $y;
    return $x eq $y;
}

sub is_deeply ($got, $want, $name = '') { return report(same_deeply($got, $want), $name, shown($got)) }

sub isa_ok ($x, $class, $name = 'the object') {
    my $c = ref $x;
    $c = $parent{$c} while $c ne '' && $c ne $class && exists $parent{$c};
    return report($c eq $class, "$name isa $class", ref $x);
}

sub like ($got, $name = '') { return report(defined $got, $name, shown($got)) }

sub throws_ok ($code, $name = '') {
    try { $code->(); return report(0, $name, 'no error') }
    catch ($e) { chomp(my $m = $e); return report(1, $name, $m) }
}

sub dies_ok ($code, $name = '') { return throws_ok($code, $name) }

sub lives_ok ($code, $name = '') {
    try { $code->(); return report(1, $name, 'lived') }
    catch ($e) { chomp(my $m = $e); return report(0, $name, $m) }
}

sub subtest ($name, $code) {
    say "# $name";
    $code->();
    return;
}

say "# 100-vector/110-access.t";
{
my $vector = Vector->initialize( 2, [ 1, 2 ] );

subtest('at method - accessing elements by index', sub {
    my $v = Vector->initialize( 3, [ 10, 20, 30 ] );

    is( $v->at(0), 10, 'at(0) returns first element' );
    is( $v->at(1), 20, 'at(1) returns second element' );
    is( $v->at(2), 30, 'at(2) returns third element' );

    # Test with different data types
    my $v2 = Vector->initialize( 2, [ 3.14, -5.2 ] );
    is( $v2->at(0), 3.14, 'at(0) works with floating point numbers' );
    is( $v2->at(1), -5.2, 'at(1) works with negative numbers' );

    # Test with single element vector
    my $v3 = Vector->initialize( 1, [ 42 ] );
    is( $v3->at(0), 42, 'at(0) works with single element vector' );
});

subtest('at method - edge cases and error conditions', sub {
    my $v = Vector->initialize( 2, [ 1, 2 ] );

    # Test accessing out of bounds (should return undef or cause error)
    throws_ok(sub { $v->at(2) }, 'at(2) on size-2 vector should cause error');

    throws_ok(sub { $v->at(-1) }, 'at(-1) should cause error');
});

subtest('index_of method - finding element positions', sub {
    my $v = Vector->initialize( 5, [ 1, 3, 5, 3, 7 ] );

    is( $v->index_of(1), 0, 'index_of(1) returns 0 for first occurrence' );
    is( $v->index_of(3), 1, 'index_of(3) returns 1 for first occurrence' );
    is( $v->index_of(5), 2, 'index_of(5) returns 2' );
    is( $v->index_of(7), 4, 'index_of(7) returns 4' );

    # Test with floating point numbers
    my $v2 = Vector->initialize( 3, [ 1.5, 2.5, 3.5 ] );
    is( $v2->index_of(2.5), 1, 'index_of works with floating point numbers' );

    # Test with negative numbers
    my $v3 = Vector->initialize( 3, [ -1, 0, 1 ] );
    is( $v3->index_of(-1), 0, 'index_of works with negative numbers' );
    is( $v3->index_of(0), 1, 'index_of works with zero' );
});

subtest('index_of method - not found cases', sub {
    my $v = Vector->initialize( 3, [ 1, 2, 3 ] );

    is( $v->index_of(4), -1, 'index_of(4) returns -1 when not found' );
    is( $v->index_of(0), -1, 'index_of(0) returns -1 when not found' );
    is( $v->index_of(-1), -1, 'index_of(-1) returns -1 when not found' );

    # Test with empty vector
    my $empty = Vector->initialize( 0, [] );
    is( $empty->index_of(1), -1, 'index_of on empty vector returns -1' );
});

subtest('index_of method - precision and comparison', sub {
    my $v = Vector->initialize( 3, [ 1.0, 2.0, 3.0 ] );

    # Test that it uses == comparison (should work with 1.0 == 1)
    is( $v->index_of(1), 0, 'index_of uses == comparison (1.0 == 1)' );
    is( $v->index_of(2), 1, 'index_of uses == comparison (2.0 == 2)' );
    is( $v->index_of(3), 2, 'index_of uses == comparison (3.0 == 3)' );
});
}

say "# 100-vector/120-scalar.t";
{
my $vector = Vector->initialize(2, [ 1, 2 ] );

subtest('sum method - basic summation', sub {
    my $v = Vector->initialize(3, [ 1, 2, 3 ] );
    is( $v->sum, 6, 'sum of [1,2,3] is 6' );

    my $v2 = Vector->initialize(4, [ 10, 20, 30, 40 ] );
    is( $v2->sum, 100, 'sum of [10,20,30,40] is 100' );

    my $v3 = Vector->initialize(1, [ 42 ] );
    is( $v3->sum, 42, 'sum of single element [42] is 42' );
});

subtest('sum method - with negative numbers', sub {
    my $v = Vector->initialize(3, [ -1, 2, -3 ] );
    is( $v->sum, -2, 'sum of [-1,2,-3] is -2' );

    my $v2 = Vector->initialize(2, [ -10, -20 ] );
    is( $v2->sum, -30, 'sum of [-10,-20] is -30' );

    my $v3 = Vector->initialize(4, [ 1, -1, 1, -1 ] );
    is( $v3->sum, 0, 'sum of [1,-1,1,-1] is 0' );
});

subtest('sum method - with floating point numbers', sub {
    my $v = Vector->initialize(3, [ 1.5, 2.5, 3.0 ] );
    is( $v->sum, 7.0, 'sum of [1.5,2.5,3.0] is 7.0' );

    my $v2 = Vector->initialize(2, [ 0.1, 0.2 ] );
    is( $v2->sum, 0.3, 'sum of [0.1,0.2] is 0.3' );
});

subtest('sum method - edge cases', sub {
    my $empty = Vector->initialize(0, [] );
    is( $empty->sum, 0, 'sum of empty vector is 0' );

    my $zeros = Vector->initialize(3, [ 0, 0, 0 ] );
    is( $zeros->sum, 0, 'sum of all zeros is 0' );
});

subtest('dot_product method - basic dot product', sub {
    my $v1 = Vector->initialize(3, [ 1, 2, 3 ] );
    my $v2 = Vector->initialize(3, [ 4, 5, 6 ] );

    # 1*4 + 2*5 + 3*6 = 4 + 10 + 18 = 32
    is( $v1->dot_product($v2), 32, 'dot product of [1,2,3] and [4,5,6] is 32' );

    my $v3 = Vector->initialize(2, [ 2, 3 ] );
    my $v4 = Vector->initialize(2, [ 1, 4 ] );

    # 2*1 + 3*4 = 2 + 12 = 14
    is( $v3->dot_product($v4), 14, 'dot product of [2,3] and [1,4] is 14' );
});

subtest('dot_product method - with negative numbers', sub {
    my $v1 = Vector->initialize(3, [ -1, 2, -3 ] );
    my $v2 = Vector->initialize(3, [ 4, -5, 6 ] );

    # (-1)*4 + 2*(-5) + (-3)*6 = -4 + (-10) + (-18) = -32
    is( $v1->dot_product($v2), -32, 'dot product with negative numbers' );

    my $v3 = Vector->initialize(2, [ -2, -3 ] );
    my $v4 = Vector->initialize(2, [ -1, -4 ] );

    # (-2)*(-1) + (-3)*(-4) = 2 + 12 = 14
    is( $v3->dot_product($v4), 14, 'dot product of two negative vectors' );
});

subtest('dot_product method - with floating point numbers', sub {
    my $v1 = Vector->initialize(2, [ 1.5, 2.5 ] );
    my $v2 = Vector->initialize(2, [ 2.0, 3.0 ] );

    # 1.5*2.0 + 2.5*3.0 = 3.0 + 7.5 = 10.5
    is( $v1->dot_product($v2), 10.5, 'dot product with floating point numbers' );
});

subtest('dot_product method - orthogonal vectors', sub {
    my $v1 = Vector->initialize(2, [ 1, 0 ] );
    my $v2 = Vector->initialize(2, [ 0, 1 ] );

    # 1*0 + 0*1 = 0
    is( $v1->dot_product($v2), 0, 'dot product of orthogonal vectors is 0' );

    my $v3 = Vector->initialize(3, [ 1, 1, 0 ] );
    my $v4 = Vector->initialize(3, [ 0, 0, 1 ] );

    # 1*0 + 1*0 + 0*1 = 0
    is( $v3->dot_product($v4), 0, 'dot product of 3D orthogonal vectors is 0' );
});

subtest('dot_product method - same vector', sub {
    my $v = Vector->initialize(3, [ 2, 3, 4 ] );

    # 2*2 + 3*3 + 4*4 = 4 + 9 + 16 = 29
    is( $v->dot_product($v), 29, 'dot product of vector with itself' );

    my $v2 = Vector->initialize(2, [ 1, 1 ] );
    is( $v2->dot_product($v2), 2, 'dot product of [1,1] with itself is 2' );
});

subtest('dot_product method - edge cases', sub {
    my $zeros1 = Vector->initialize(3, [ 0, 0, 0 ] );
    my $zeros2 = Vector->initialize(3, [ 0, 0, 0 ] );

    is( $zeros1->dot_product($zeros2), 0, 'dot product of zero vectors is 0' );

    my $v = Vector->initialize(2, [ 1, 2 ] );
    my $zeros = Vector->initialize(2, [ 0, 0 ] );

    is( $v->dot_product($zeros), 0, 'dot product with zero vector is 0' );
});
}

say "# 100-vector/130-matrix.t";
{
my $vector = Vector->initialize( 2, [ 1, 2 ] );

subtest('matrix_multiply method - basic vector-matrix multiplication', sub {
    # Create a 2x2 matrix: [[1, 2], [3, 4]]
    my $matrix = Matrix->new(
        shape => [2, 2],
        data => [1, 2, 3, 4]
    );

    # Vector [1, 2] * Matrix [[1,2], [3,4]]
    # Result should be [1*1+2*3, 1*2+2*4] = [7, 10]
    my $vector = Vector->initialize( 2, [ 1, 2 ] );
    my $result = $vector->matrix_multiply($matrix);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 2, 'result vector has correct size' );
    is( $result->at(0), 7, 'first element of result is 7' );
    is( $result->at(1), 10, 'second element of result is 10' );
});

subtest('matrix_multiply method - with 3x3 matrix', sub {
    # Create a 3x3 matrix: [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    my $matrix = Matrix->new(
        shape => [3, 3],
        data => [1, 2, 3, 4, 5, 6, 7, 8, 9]
    );

    # Vector [1, 2, 3] * Matrix [[1,2,3], [4,5,6], [7,8,9]]
    # Result should be [1*1+2*4+3*7, 1*2+2*5+3*8, 1*3+2*6+3*9] = [30, 36, 42]
    my $vector = Vector->initialize( 3, [ 1, 2, 3 ] );
    my $result = $vector->matrix_multiply($matrix);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 3, 'result vector has correct size' );
    is( $result->at(0), 30, 'first element of result is 30' );
    is( $result->at(1), 36, 'second element of result is 36' );
    is( $result->at(2), 42, 'third element of result is 42' );
});

subtest('matrix_multiply method - with identity matrix', sub {
    # Create a 3x3 identity matrix
    my $identity = Matrix->eye(3);

    # Vector [5, 10, 15] * Identity matrix should return the same vector
    my $vector = Vector->initialize( 3, [ 5, 10, 15 ] );
    my $result = $vector->matrix_multiply($identity);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 3, 'result vector has correct size' );
    is( $result->at(0), 5, 'first element unchanged (5)' );
    is( $result->at(1), 10, 'second element unchanged (10)' );
    is( $result->at(2), 15, 'third element unchanged (15)' );
});

subtest('matrix_multiply method - with diagonal matrix', sub {
    # Create a diagonal matrix from vector [2, 3, 4]
    my $diag_vector = Vector->initialize( 3, [ 2, 3, 4 ] );
    my $diagonal = Matrix->diagonal($diag_vector);

    # Vector [1, 1, 1] * Diagonal matrix [[2,0,0], [0,3,0], [0,0,4]]
    # Result should be [1*2+1*0+1*0, 1*0+1*3+1*0, 1*0+1*0+1*4] = [2, 3, 4]
    my $vector = Vector->initialize( 3, [ 1, 1, 1 ] );
    my $result = $vector->matrix_multiply($diagonal);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 3, 'result vector has correct size' );
    is( $result->at(0), 2, 'first element is 2' );
    is( $result->at(1), 3, 'second element is 3' );
    is( $result->at(2), 4, 'third element is 4' );
});

subtest('matrix_multiply method - with floating point numbers', sub {
    # Create a 2x2 matrix with floating point numbers: [[1.5, 2.5], [3.5, 4.5]]
    my $matrix = Matrix->new(
        shape => [2, 2],
        data => [1.5, 2.5, 3.5, 4.5]
    );

    # Vector [2.0, 3.0] * Matrix [[1.5,2.5], [3.5,4.5]]
    # Result should be [2.0*1.5+3.0*3.5, 2.0*2.5+3.0*4.5] = [13.5, 18.5]
    my $vector = Vector->initialize( 2, [ 2.0, 3.0 ] );
    my $result = $vector->matrix_multiply($matrix);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 2, 'result vector has correct size' );
    is( $result->at(0), 13.5, 'first element of result is 13.5' );
    is( $result->at(1), 18.5, 'second element of result is 18.5' );
});

subtest('matrix_multiply method - with negative numbers', sub {
    # Create a 2x2 matrix with negative numbers: [[-1, -2], [-3, -4]]
    my $matrix = Matrix->new(
        shape => [2, 2],
        data => [-1, -2, -3, -4]
    );

    # Vector [1, 2] * Matrix [[-1,-2], [-3,-4]]
    # Result should be [1*(-1)+2*(-3), 1*(-2)+2*(-4)] = [-7, -10]
    my $vector = Vector->initialize( 2, [ 1, 2 ] );
    my $result = $vector->matrix_multiply($matrix);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 2, 'result vector has correct size' );
    is( $result->at(0), -7, 'first element of result is -7' );
    is( $result->at(1), -10, 'second element of result is -10' );
});

subtest('matrix_multiply method - with zero matrix', sub {
    # Create a 2x2 zero matrix: [[0, 0], [0, 0]]
    my $matrix = Matrix->new(
        shape => [2, 2],
        data => [0, 0, 0, 0]
    );

    # Vector [1, 2] * Zero matrix should return zero vector
    my $vector = Vector->initialize( 2, [ 1, 2 ] );
    my $result = $vector->matrix_multiply($matrix);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 2, 'result vector has correct size' );
    is( $result->at(0), 0, 'first element is 0' );
    is( $result->at(1), 0, 'second element is 0' );
});

subtest('matrix_multiply method - with zero vector', sub {
    # Create a 2x2 matrix: [[1, 2], [3, 4]]
    my $matrix = Matrix->new(
        shape => [2, 2],
        data => [1, 2, 3, 4]
    );

    # Zero vector [0, 0] * Matrix should return zero vector
    my $vector = Vector->initialize( 2, [ 0, 0 ] );
    my $result = $vector->matrix_multiply($matrix);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 2, 'result vector has correct size' );
    is( $result->at(0), 0, 'first element is 0' );
    is( $result->at(1), 0, 'second element is 0' );
});

subtest('matrix_multiply method - size validation', sub {
    # Test that vector size must match matrix rows
    my $matrix = Matrix->new(
        shape => [3, 2],
        data => [1, 2, 3, 4, 5, 6]
    );

    # Vector of size 2 trying to multiply with 3x2 matrix should work
    my $vector = Vector->initialize( 2, [ 1, 2 ] );
    my $result = $vector->matrix_multiply($matrix);

    isa_ok( $result, 'Vector', 'matrix_multiply returns a Vector' );
    is( $result->size, 2, 'result vector has correct size (matrix cols)' );
});
}

say "# 100-vector/150-math.t";
{
my $vector = Vector->initialize(2, [ 1, 2 ] );

subtest('neg method - negation operation', sub {
    my $v = Vector->initialize(3, [ 1, 2, 3 ] );
    my $negated = $v->neg;

    isa_ok( $negated, 'Vector', 'neg returns a Vector' );
    is( $negated->size, 3, 'result has correct size' );
    is( $negated->at(0), -1, 'first element negated' );
    is( $negated->at(1), -2, 'second element negated' );
    is( $negated->at(2), -3, 'third element negated' );

    # Test with negative numbers
    my $v2 = Vector->initialize(3, [ -1, -2, -3 ] );
    my $negated2 = $v2->neg;
    is( $negated2->at(0), 1, 'negating negative gives positive' );
    is( $negated2->at(1), 2, 'negating negative gives positive' );
    is( $negated2->at(2), 3, 'negating negative gives positive' );

    # Test with mixed signs
    my $v3 = Vector->initialize(3, [ -1, 2, -3 ] );
    my $negated3 = $v3->neg;
    is( $negated3->at(0), 1, 'negating -1 gives 1' );
    is( $negated3->at(1), -2, 'negating 2 gives -2' );
    is( $negated3->at(2), 3, 'negating -3 gives 3' );
});

subtest('neg method - with floating point numbers', sub {
    my $v = Vector->initialize(3, [ 1.5, -2.5, 3.14 ] );
    my $negated = $v->neg;

    is( $negated->at(0), -1.5, 'negating 1.5 gives -1.5' );
    is( $negated->at(1), 2.5, 'negating -2.5 gives 2.5' );
    is( $negated->at(2), -3.14, 'negating 3.14 gives -3.14' );
});

subtest('add method - with scalar values', sub {
    my $v = Vector->initialize(3, [ 1, 2, 3 ] );

    # Test addition with scalar
    my $added = $v->add(5);
    isa_ok( $added, 'Vector', 'add returns a Vector' );
    is( $added->size, 3, 'result has correct size' );
    is( $added->at(0), 6, 'first element + 5 = 6' );
    is( $added->at(1), 7, 'second element + 5 = 7' );
    is( $added->at(2), 8, 'third element + 5 = 8' );

    # Test with negative scalar
    my $added_neg = $v->add(-2);
    is( $added_neg->at(0), -1, 'first element + (-2) = -1' );
    is( $added_neg->at(1), 0, 'second element + (-2) = 0' );
    is( $added_neg->at(2), 1, 'third element + (-2) = 1' );

    # Test with zero
    my $added_zero = $v->add(0);
    is( $added_zero->at(0), 1, 'adding zero preserves original' );
    is( $added_zero->at(1), 2, 'adding zero preserves original' );
    is( $added_zero->at(2), 3, 'adding zero preserves original' );
});

subtest('add method - with another vector', sub {
    my $v1 = Vector->initialize(3, [ 1, 2, 3 ] );
    my $v2 = Vector->initialize(3, [ 4, 5, 6 ] );

    my $added = $v1->add($v2);
    isa_ok( $added, 'Vector', 'add returns a Vector' );
    is( $added->size, 3, 'result has correct size' );
    is( $added->at(0), 5, 'first elements: 1 + 4 = 5' );
    is( $added->at(1), 7, 'second elements: 2 + 5 = 7' );
    is( $added->at(2), 9, 'third elements: 3 + 6 = 9' );

    # Test with negative numbers
    my $v3 = Vector->initialize(3, [ -1, -2, -3 ] );
    my $added_neg = $v1->add($v3);
    is( $added_neg->at(0), 0, 'first elements: 1 + (-1) = 0' );
    is( $added_neg->at(1), 0, 'second elements: 2 + (-2) = 0' );
    is( $added_neg->at(2), 0, 'third elements: 3 + (-3) = 0' );
});

subtest('sub method - with scalar values', sub {
    my $v = Vector->initialize(3, [ 5, 10, 15 ] );

    # Test subtraction with scalar
    my $subtracted = $v->sub(2);
    isa_ok( $subtracted, 'Vector', 'sub returns a Vector' );
    is( $subtracted->size, 3, 'result has correct size' );
    is( $subtracted->at(0), 3, 'first element - 2 = 3' );
    is( $subtracted->at(1), 8, 'second element - 2 = 8' );
    is( $subtracted->at(2), 13, 'third element - 2 = 13' );

    # Test with negative scalar (should add)
    my $subtracted_neg = $v->sub(-3);
    is( $subtracted_neg->at(0), 8, 'first element - (-3) = 8' );
    is( $subtracted_neg->at(1), 13, 'second element - (-3) = 13' );
    is( $subtracted_neg->at(2), 18, 'third element - (-3) = 18' );
});

subtest('sub method - with another vector', sub {
    my $v1 = Vector->initialize(3, [ 10, 20, 30 ] );
    my $v2 = Vector->initialize(3, [ 3, 7, 12 ] );

    my $subtracted = $v1->sub($v2);
    isa_ok( $subtracted, 'Vector', 'sub returns a Vector' );
    is( $subtracted->size, 3, 'result has correct size' );
    is( $subtracted->at(0), 7, 'first elements: 10 - 3 = 7' );
    is( $subtracted->at(1), 13, 'second elements: 20 - 7 = 13' );
    is( $subtracted->at(2), 18, 'third elements: 30 - 12 = 18' );

    # Test with negative result
    my $v3 = Vector->initialize(3, [ 1, 2, 3 ] );
    my $v4 = Vector->initialize(3, [ 5, 10, 15 ] );
    my $subtracted_neg = $v3->sub($v4);
    is( $subtracted_neg->at(0), -4, 'first elements: 1 - 5 = -4' );
    is( $subtracted_neg->at(1), -8, 'second elements: 2 - 10 = -8' );
    is( $subtracted_neg->at(2), -12, 'third elements: 3 - 15 = -12' );
});

subtest('mul method - with scalar values', sub {
    my $v = Vector->initialize(3, [ 2, 3, 4 ] );

    # Test multiplication with scalar
    my $multiplied = $v->mul(3);
    isa_ok( $multiplied, 'Vector', 'mul returns a Vector' );
    is( $multiplied->size, 3, 'result has correct size' );
    is( $multiplied->at(0), 6, 'first element * 3 = 6' );
    is( $multiplied->at(1), 9, 'second element * 3 = 9' );
    is( $multiplied->at(2), 12, 'third element * 3 = 12' );

    # Test with negative scalar
    my $multiplied_neg = $v->mul(-2);
    is( $multiplied_neg->at(0), -4, 'first element * (-2) = -4' );
    is( $multiplied_neg->at(1), -6, 'second element * (-2) = -6' );
    is( $multiplied_neg->at(2), -8, 'third element * (-2) = -8' );

    # Test with zero
    my $multiplied_zero = $v->mul(0);
    is( $multiplied_zero->at(0), 0, 'multiplying by zero gives zero' );
    is( $multiplied_zero->at(1), 0, 'multiplying by zero gives zero' );
    is( $multiplied_zero->at(2), 0, 'multiplying by zero gives zero' );
});

subtest('mul method - with another vector', sub {
    my $v1 = Vector->initialize(3, [ 2, 3, 4 ] );
    my $v2 = Vector->initialize(3, [ 5, 6, 7 ] );

    my $multiplied = $v1->mul($v2);
    isa_ok( $multiplied, 'Vector', 'mul returns a Vector' );
    is( $multiplied->size, 3, 'result has correct size' );
    is( $multiplied->at(0), 10, 'first elements: 2 * 5 = 10' );
    is( $multiplied->at(1), 18, 'second elements: 3 * 6 = 18' );
    is( $multiplied->at(2), 28, 'third elements: 4 * 7 = 28' );

    # Test with negative numbers
    my $v3 = Vector->initialize(3, [ -1, 2, -3 ] );
    my $v4 = Vector->initialize(3, [ 4, -5, 6 ] );
    my $multiplied_neg = $v3->mul($v4);
    is( $multiplied_neg->at(0), -4, 'first elements: -1 * 4 = -4' );
    is( $multiplied_neg->at(1), -10, 'second elements: 2 * (-5) = -10' );
    is( $multiplied_neg->at(2), -18, 'third elements: -3 * 6 = -18' );
});

subtest('div method - with scalar values', sub {
    my $v = Vector->initialize(3, [ 6, 9, 12 ] );

    # Test division with scalar
    my $divided = $v->div(3);
    isa_ok( $divided, 'Vector', 'div returns a Vector' );
    is( $divided->size, 3, 'result has correct size' );
    is( $divided->at(0), 2, 'first element / 3 = 2' );
    is( $divided->at(1), 3, 'second element / 3 = 3' );
    is( $divided->at(2), 4, 'third element / 3 = 4' );

    # Test with negative scalar
    my $divided_neg = $v->div(-2);
    is( $divided_neg->at(0), -3, 'first element / (-2) = -3' );
    is( $divided_neg->at(1), -4.5, 'second element / (-2) = -4.5' );
    is( $divided_neg->at(2), -6, 'third element / (-2) = -6' );
});

subtest('div method - with another vector', sub {
    my $v1 = Vector->initialize(3, [ 12, 15, 18 ] );
    my $v2 = Vector->initialize(3, [ 3, 5, 6 ] );

    my $divided = $v1->div($v2);
    isa_ok( $divided, 'Vector', 'div returns a Vector' );
    is( $divided->size, 3, 'result has correct size' );
    is( $divided->at(0), 4, 'first elements: 12 / 3 = 4' );
    is( $divided->at(1), 3, 'second elements: 15 / 5 = 3' );
    is( $divided->at(2), 3, 'third elements: 18 / 6 = 3' );

    # Test with floating point result
    my $v3 = Vector->initialize(3, [ 7, 8, 9 ] );
    my $v4 = Vector->initialize(3, [ 2, 3, 4 ] );
    my $divided_float = $v3->div($v4);
    is( $divided_float->at(0), 3.5, 'first elements: 7 / 2 = 3.5' );
    is( $divided_float->at(1), 2.66666666666667, 'second elements: 8 / 3 ~~ 2.667' );
    is( $divided_float->at(2), 2.25, 'third elements: 9 / 4 = 2.25' );
});

subtest('mod method - with scalar values', sub {
    my $v = Vector->initialize(3, [ 7, 10, 15 ] );

    # Test modulo with scalar
    my $modded = $v->mod(3);
    isa_ok( $modded, 'Vector', 'mod returns a Vector' );
    is( $modded->size, 3, 'result has correct size' );
    is( $modded->at(0), 1, 'first element % 3 = 1' );
    is( $modded->at(1), 1, 'second element % 3 = 1' );
    is( $modded->at(2), 0, 'third element % 3 = 0' );

    # Test with different modulus
    my $modded2 = $v->mod(4);
    is( $modded2->at(0), 3, 'first element % 4 = 3' );
    is( $modded2->at(1), 2, 'second element % 4 = 2' );
    is( $modded2->at(2), 3, 'third element % 4 = 3' );
});

subtest('mod method - with another vector', sub {
    my $v1 = Vector->initialize(3, [ 10, 15, 20 ] );
    my $v2 = Vector->initialize(3, [ 3, 4, 6 ] );

    my $modded = $v1->mod($v2);
    isa_ok( $modded, 'Vector', 'mod returns a Vector' );
    is( $modded->size, 3, 'result has correct size' );
    is( $modded->at(0), 1, 'first elements: 10 % 3 = 1' );
    is( $modded->at(1), 3, 'second elements: 15 % 4 = 3' );
    is( $modded->at(2), 2, 'third elements: 20 % 6 = 2' );

    # Test with exact division (remainder 0)
    my $v3 = Vector->initialize(3, [ 12, 15, 18 ] );
    my $v4 = Vector->initialize(3, [ 3, 5, 6 ] );
    my $modded_zero = $v3->mod($v4);
    is( $modded_zero->at(0), 0, 'first elements: 12 % 3 = 0' );
    is( $modded_zero->at(1), 0, 'second elements: 15 % 5 = 0' );
    is( $modded_zero->at(2), 0, 'third elements: 18 % 6 = 0' );
});

# left out: 'math operations - with floating point numbers', of an overloaded operator (overloading is cut)

subtest('math operations - edge cases', sub {
    # Test with zero vector
    my $v = Vector->initialize(3, [ 1, 2, 3 ] );
    my $zeros = Vector->initialize(3, [ 0, 0, 0 ] );

    my $added = $v->add($zeros);
    is( $added->at(0), 1, 'adding zero vector preserves original' );
    is( $added->at(1), 2, 'adding zero vector preserves original' );
    is( $added->at(2), 3, 'adding zero vector preserves original' );

    my $multiplied = $v->mul($zeros);
    is( $multiplied->at(0), 0, 'multiplying by zero vector gives zero' );
    is( $multiplied->at(1), 0, 'multiplying by zero vector gives zero' );
    is( $multiplied->at(2), 0, 'multiplying by zero vector gives zero' );

    # Test with single element vector
    my $single = Vector->initialize(1, [ 42 ] );
    my $negated = $single->neg;
    is( $negated->at(0), -42, 'negating single element works' );

    my $doubled = $single->mul(2);
    is( $doubled->at(0), 84, 'multiplying single element works' );
});

subtest('abs method - absolute value operation', sub {
    my $v = Vector->initialize(4, [-1, 2, -3, 4] );
    my $abs_result = $v->abs;

    isa_ok( $abs_result, 'Vector', 'abs returns a Vector' );
    is( $abs_result->size, 4, 'result has correct size' );
    is( $abs_result->at(0), 1, 'element at 0: abs(-1) is 1' );
    is( $abs_result->at(1), 2, 'element at 1: abs(2) is 2' );
    is( $abs_result->at(2), 3, 'element at 2: abs(-3) is 3' );
    is( $abs_result->at(3), 4, 'element at 3: abs(4) is 4' );

    # Test with all negative numbers
    my $v2 = Vector->initialize(4, [-1, -2, -3, -4] );
    my $abs_result2 = $v2->abs;
    is( $abs_result2->at(0), 1, 'all negative: abs(-1) is 1' );
    is( $abs_result2->at(1), 2, 'all negative: abs(-2) is 2' );
    is( $abs_result2->at(2), 3, 'all negative: abs(-3) is 3' );
    is( $abs_result2->at(3), 4, 'all negative: abs(-4) is 4' );
});

subtest('abs method - with floating point numbers', sub {
    my $v = Vector->initialize(4, [-1.5, 2.5, -3.5, 4.5] );
    my $abs_result = $v->abs;

    is( $abs_result->at(0), 1.5, 'floating point: abs(-1.5) is 1.5' );
    is( $abs_result->at(1), 2.5, 'floating point: abs(2.5) is 2.5' );
    is( $abs_result->at(2), 3.5, 'floating point: abs(-3.5) is 3.5' );
    is( $abs_result->at(3), 4.5, 'floating point: abs(4.5) is 4.5' );
});

subtest('trunc method - truncation operation', sub {
    my $v = Vector->initialize(4, [1.7, 2.3, 3.9, 4.1] );
    my $trunc_result = $v->trunc;

    isa_ok( $trunc_result, 'Vector', 'trunc returns a Vector' );
    is( $trunc_result->size, 4, 'result has correct size' );
    is( $trunc_result->at(0), 1, 'element at 0: trunc(1.7) is 1' );
    is( $trunc_result->at(1), 2, 'element at 1: trunc(2.3) is 2' );
    is( $trunc_result->at(2), 3, 'element at 2: trunc(3.9) is 3' );
    is( $trunc_result->at(3), 4, 'element at 3: trunc(4.1) is 4' );

    # Test with negative numbers
    my $v2 = Vector->initialize(4, [-1.7, -2.3, -3.9, -4.1] );
    my $trunc_result2 = $v2->trunc;
    is( $trunc_result2->at(0), -1, 'negative: trunc(-1.7) is -1' );
    is( $trunc_result2->at(1), -2, 'negative: trunc(-2.3) is -2' );
    is( $trunc_result2->at(2), -3, 'negative: trunc(-3.9) is -3' );
    is( $trunc_result2->at(3), -4, 'negative: trunc(-4.1) is -4' );
});

subtest('trunc method - with integers', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );
    my $trunc_result = $v->trunc;

    is( $trunc_result->at(0), 1, 'integer: trunc(1) is 1' );
    is( $trunc_result->at(1), 2, 'integer: trunc(2) is 2' );
    is( $trunc_result->at(2), 3, 'integer: trunc(3) is 3' );
    is( $trunc_result->at(3), 4, 'integer: trunc(4) is 4' );
});
}

say "# 100-vector/160-concat.t";
{
my $vector = Vector->initialize(2, [ 1, 2 ] );

subtest('concat method - basic concatenation', sub {
    my $v1 = Vector->initialize(2, [ 1, 2 ] );
    my $v2 = Vector->initialize(3, [ 3, 4, 5 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 5, 'result vector has correct size (2+3=5)' );
    is( $result->at(0), 1, 'first element is 1' );
    is( $result->at(1), 2, 'second element is 2' );
    is( $result->at(2), 3, 'third element is 3' );
    is( $result->at(3), 4, 'fourth element is 4' );
    is( $result->at(4), 5, 'fifth element is 5' );
});

subtest('concat method - with single element vectors', sub {
    my $v1 = Vector->initialize(1, [ 10 ] );
    my $v2 = Vector->initialize(1, [ 20 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 2, 'result vector has correct size (1+1=2)' );
    is( $result->at(0), 10, 'first element is 10' );
    is( $result->at(1), 20, 'second element is 20' );
});

subtest('concat method - with empty vectors', sub {
    my $v1 = Vector->initialize(0, [] );
    my $v2 = Vector->initialize(3, [ 1, 2, 3 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 3, 'result vector has correct size (0+3=3)' );
    is( $result->at(0), 1, 'first element is 1' );
    is( $result->at(1), 2, 'second element is 2' );
    is( $result->at(2), 3, 'third element is 3' );

    # Test concat with empty vector as second argument
    my $v3 = Vector->initialize(2, [ 4, 5 ] );
    my $v4 = Vector->initialize(0, [] );

    my $result2 = Vector->concat($v3, $v4);

    isa_ok( $result2, 'Vector', 'concat returns a Vector' );
    is( $result2->size, 2, 'result vector has correct size (2+0=2)' );
    is( $result2->at(0), 4, 'first element is 4' );
    is( $result2->at(1), 5, 'second element is 5' );

    # Test concat with both empty vectors
    my $v5 = Vector->initialize(0, [] );
    my $v6 = Vector->initialize(0, [] );

    my $result3 = Vector->concat($v5, $v6);

    isa_ok( $result3, 'Vector', 'concat returns a Vector' );
    is( $result3->size, 0, 'result vector has correct size (0+0=0)' );
});

subtest('concat method - with floating point numbers', sub {
    my $v1 = Vector->initialize(2, [ 1.5, 2.5 ] );
    my $v2 = Vector->initialize(2, [ 3.14, 4.2 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 4, 'result vector has correct size (2+2=4)' );
    is( $result->at(0), 1.5, 'first element is 1.5' );
    is( $result->at(1), 2.5, 'second element is 2.5' );
    is( $result->at(2), 3.14, 'third element is 3.14' );
    is( $result->at(3), 4.2, 'fourth element is 4.2' );
});

subtest('concat method - with negative numbers', sub {
    my $v1 = Vector->initialize(2, [ -1, -2 ] );
    my $v2 = Vector->initialize(3, [ -3, 0, 3 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 5, 'result vector has correct size (2+3=5)' );
    is( $result->at(0), -1, 'first element is -1' );
    is( $result->at(1), -2, 'second element is -2' );
    is( $result->at(2), -3, 'third element is -3' );
    is( $result->at(3), 0, 'fourth element is 0' );
    is( $result->at(4), 3, 'fifth element is 3' );
});

subtest('concat method - with mixed data types', sub {
    my $v1 = Vector->initialize(2, [ 1, 2.5 ] );
    my $v2 = Vector->initialize(2, [ -3, 0 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 4, 'result vector has correct size (2+2=4)' );
    is( $result->at(0), 1, 'first element is 1' );
    is( $result->at(1), 2.5, 'second element is 2.5' );
    is( $result->at(2), -3, 'third element is -3' );
    is( $result->at(3), 0, 'fourth element is 0' );
});

subtest('concat method - order preservation', sub {
    my $v1 = Vector->initialize(3, [ 10, 20, 30 ] );
    my $v2 = Vector->initialize(3, [ 40, 50, 60 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 6, 'result vector has correct size (3+3=6)' );

    # Verify order is preserved: first vector elements, then second vector elements
    is( $result->at(0), 10, 'first element from first vector' );
    is( $result->at(1), 20, 'second element from first vector' );
    is( $result->at(2), 30, 'third element from first vector' );
    is( $result->at(3), 40, 'first element from second vector' );
    is( $result->at(4), 50, 'second element from second vector' );
    is( $result->at(5), 60, 'third element from second vector' );
});

subtest('concat method - with large vectors', sub {
    my $v1 = Vector->initialize(5, [ 1, 2, 3, 4, 5 ] );
    my $v2 = Vector->initialize(5, [ 6, 7, 8, 9, 10 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 10, 'result vector has correct size (5+5=10)' );

    # Verify all elements are in correct order
    for my $i (0..9) {
        is( $result->at($i), $i + 1, "element at index $i is " . ($i + 1) );
    }
});

subtest('concat method - with zero vectors', sub {
    my $v1 = Vector->initialize(3, [ 0, 0, 0 ] );
    my $v2 = Vector->initialize(2, [ 0, 0 ] );

    my $result = Vector->concat($v1, $v2);

    isa_ok( $result, 'Vector', 'concat returns a Vector' );
    is( $result->size, 5, 'result vector has correct size (3+2=5)' );

    # Verify all elements are zero
    for my $i (0..4) {
        is( $result->at($i), 0, "element at index $i is 0" );
    }
});

subtest('concat method - immutability of input vectors', sub {
    my $v1 = Vector->initialize(2, [ 1, 2 ] );
    my $v2 = Vector->initialize(2, [ 3, 4 ] );

    # Store original values
    my $v1_orig_0 = $v1->at(0);
    my $v1_orig_1 = $v1->at(1);
    my $v2_orig_0 = $v2->at(0);
    my $v2_orig_1 = $v2->at(1);

    # Perform concatenation
    my $result = Vector->concat($v1, $v2);

    # Verify original vectors are unchanged
    is( $v1->at(0), $v1_orig_0, 'first vector first element unchanged' );
    is( $v1->at(1), $v1_orig_1, 'first vector second element unchanged' );
    is( $v2->at(0), $v2_orig_0, 'second vector first element unchanged' );
    is( $v2->at(1), $v2_orig_1, 'second vector second element unchanged' );

    # Verify result is correct
    is( $result->size, 4, 'result vector has correct size' );
    is( $result->at(0), 1, 'result first element is 1' );
    is( $result->at(1), 2, 'result second element is 2' );
    is( $result->at(2), 3, 'result third element is 3' );
    is( $result->at(3), 4, 'result fourth element is 4' );
});
}

say "# 100-vector/170-reductions.t";
{
subtest('sum method - basic summation', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );
    my $sum = $v->sum;

    is( $sum, 10, 'sum of [1,2,3,4] is 10' );

    # Test with different values
    my $v2 = Vector->initialize(5, [1, 2, 3, 4, 5] );
    my $sum2 = $v2->sum;
    is( $sum2, 15, 'sum of [1..5] is 15' );

    # Test with negative numbers
    my $v3 = Vector->initialize(4, [-1, -2, -3, -4] );
    my $sum3 = $v3->sum;
    is( $sum3, -10, 'sum of negative numbers is correct' );

    # Test with mixed signs
    my $v4 = Vector->initialize(4, [1, -2, 3, -4] );
    my $sum4 = $v4->sum;
    is( $sum4, -2, 'sum of mixed signs is correct' );
});

subtest('sum method - with floating point numbers', sub {
    my $v = Vector->initialize(4, [1.5, 2.5, 3.5, 4.5] );
    my $sum = $v->sum;

    is( $sum, 12.0, 'sum of floating point numbers is correct' );

    # Test with more precision
    my $v2 = Vector->initialize(4, [0.1, 0.2, 0.3, 0.4] );
    my $sum2 = $v2->sum;
    is( $sum2, 1.0, 'sum of small floating point numbers is correct' );
});

subtest('sum method - edge cases', sub {
    # Test with zero vector
    my $zeros = Vector->initialize(4, [0, 0, 0, 0] );
    my $sum_zeros = $zeros->sum;
    is( $sum_zeros, 0, 'sum of zero vector is 0' );

    # Test with single element
    my $single = Vector->initialize(1, [42] );
    my $sum_single = $single->sum;
    is( $sum_single, 42, 'sum of single element is the element itself' );

    # Test with larger vector
    my @data = (1..100);
    my $large = Vector->initialize(100, \@data );
    my $sum_large = $large->sum;
    is( $sum_large, 5050, 'sum of 1..100 is 5050' );
});

subtest('min_value method - finding minimum value', sub {
    my $v = Vector->initialize(4, [5, 2, 8, 1] );
    my $min = $v->min_value;

    is( $min, 1, 'min_value of [5,2,8,1] is 1' );

    # Test with different values
    my $v2 = Vector->initialize(5, [9, 8, 7, 6, 5] );
    my $min2 = $v2->min_value;
    is( $min2, 5, 'min_value of [9..5] is 5' );

    # Test with negative numbers
    my $v3 = Vector->initialize(4, [-1, -5, -3, -2] );
    my $min3 = $v3->min_value;
    is( $min3, -5, 'min_value of negative numbers is correct' );

    # Test with mixed signs
    my $v4 = Vector->initialize(4, [1, -2, 3, -4] );
    my $min4 = $v4->min_value;
    is( $min4, -4, 'min_value of mixed signs is correct' );
});

subtest('min_value method - with floating point numbers', sub {
    my $v = Vector->initialize(4, [1.5, 2.5, 0.5, 3.5] );
    my $min = $v->min_value;

    is( $min, 0.5, 'min_value of floating point numbers is correct' );

    # Test with negative floating point
    my $v2 = Vector->initialize(4, [-1.5, -2.5, -0.5, -3.5] );
    my $min2 = $v2->min_value;
    is( $min2, -3.5, 'min_value of negative floating point numbers is correct' );
});

subtest('min_value method - edge cases', sub {
    # Test with all same values
    my $same = Vector->initialize(4, [5, 5, 5, 5] );
    my $min_same = $same->min_value;
    is( $min_same, 5, 'min_value of all same values is that value' );

    # Test with single element
    my $single = Vector->initialize(1, [42] );
    my $min_single = $single->min_value;
    is( $min_single, 42, 'min_value of single element is the element itself' );

    # Test with zero vector
    my $zeros = Vector->initialize(4, [0, 0, 0, 0] );
    my $min_zeros = $zeros->min_value;
    is( $min_zeros, 0, 'min_value of zero vector is 0' );
});

subtest('max_value method - finding maximum value', sub {
    my $v = Vector->initialize(4, [5, 2, 8, 1] );
    my $max = $v->max_value;

    is( $max, 8, 'max_value of [5,2,8,1] is 8' );

    # Test with different values
    my $v2 = Vector->initialize(5, [1, 2, 3, 4, 5] );
    my $max2 = $v2->max_value;
    is( $max2, 5, 'max_value of [1..5] is 5' );

    # Test with negative numbers
    my $v3 = Vector->initialize(4, [-1, -5, -3, -2] );
    my $max3 = $v3->max_value;
    is( $max3, -1, 'max_value of negative numbers is correct' );

    # Test with mixed signs
    my $v4 = Vector->initialize(4, [1, -2, 3, -4] );
    my $max4 = $v4->max_value;
    is( $max4, 3, 'max_value of mixed signs is correct' );
});

subtest('max_value method - with floating point numbers', sub {
    my $v = Vector->initialize(4, [1.5, 2.5, 0.5, 3.5] );
    my $max = $v->max_value;

    is( $max, 3.5, 'max_value of floating point numbers is correct' );

    # Test with negative floating point
    my $v2 = Vector->initialize(4, [-1.5, -2.5, -0.5, -3.5] );
    my $max2 = $v2->max_value;
    is( $max2, -0.5, 'max_value of negative floating point numbers is correct' );
});

subtest('max_value method - edge cases', sub {
    # Test with all same values
    my $same = Vector->initialize(4, [5, 5, 5, 5] );
    my $max_same = $same->max_value;
    is( $max_same, 5, 'max_value of all same values is that value' );

    # Test with single element
    my $single = Vector->initialize(1, [42] );
    my $max_single = $single->max_value;
    is( $max_single, 42, 'max_value of single element is the element itself' );

    # Test with zero vector
    my $zeros = Vector->initialize(4, [0, 0, 0, 0] );
    my $max_zeros = $zeros->max_value;
    is( $max_zeros, 0, 'max_value of zero vector is 0' );
});
}

say "# 100-vector/180-comparisons.t";
{
subtest('eq method - equality comparison with scalar', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );

    # Test equality with scalar
    my $eq_result = $v->eq(2);
    isa_ok( $eq_result, 'Vector', 'eq returns a Vector' );
    is( $eq_result->size, 4, 'result has correct size' );
    is( $eq_result->at(0), 0, 'element at 0: 1 == 2 is false (empty string)' );
    is( $eq_result->at(1), 1, 'element at 1: 2 == 2 is true (1)' );
    is( $eq_result->at(2), 0, 'element at 2: 3 == 2 is false (empty string)' );
    is( $eq_result->at(3), 0, 'element at 3: 4 == 2 is false (empty string)' );

    # Test with different scalar
    my $eq_result2 = $v->eq(3);
    is( $eq_result2->at(2), 1, 'element at 2: 3 == 3 is true (1)' );
    is( $eq_result2->at(0), 0, 'element at 0: 1 == 3 is false (empty string)' );
});

subtest('eq method - equality comparison with vector', sub {
    my $v1 = Vector->initialize(4, [1, 2, 3, 4] );
    my $v2 = Vector->initialize(4, [1, 2, 3, 4] );
    my $v3 = Vector->initialize(4, [1, 2, 3, 5] );

    # Test equality with identical vector
    my $eq_result = $v1->eq($v2);
    isa_ok( $eq_result, 'Vector', 'eq returns a Vector' );
    is( $eq_result->at(0), 1, 'identical vectors: element at 0 is equal' );
    is( $eq_result->at(1), 1, 'identical vectors: element at 1 is equal' );
    is( $eq_result->at(2), 1, 'identical vectors: element at 2 is equal' );
    is( $eq_result->at(3), 1, 'identical vectors: element at 3 is equal' );

    # Test equality with different vector
    my $eq_result2 = $v1->eq($v3);
    is( $eq_result2->at(0), 1, 'different vectors: element at 0 is equal' );
    is( $eq_result2->at(1), 1, 'different vectors: element at 1 is equal' );
    is( $eq_result2->at(2), 1, 'different vectors: element at 2 is equal' );
    is( $eq_result2->at(3), 0, 'different vectors: element at 3 is not equal' );
});

subtest('ne method - inequality comparison with scalar', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );

    # Test inequality with scalar
    my $ne_result = $v->ne(2);
    isa_ok( $ne_result, 'Vector', 'ne returns a Vector' );
    is( $ne_result->at(0), 1, 'element at 0: 1 != 2 is true (1)' );
    is( $ne_result->at(1), 0, 'element at 1: 2 != 2 is false (empty string)' );
    is( $ne_result->at(2), 1, 'element at 2: 3 != 2 is true (1)' );
    is( $ne_result->at(3), 1, 'element at 3: 4 != 2 is true (1)' );
});

subtest('ne method - inequality comparison with vector', sub {
    my $v1 = Vector->initialize(4, [1, 2, 3, 4] );
    my $v2 = Vector->initialize(4, [1, 2, 3, 4] );
    my $v3 = Vector->initialize(4, [1, 2, 3, 5] );

    # Test inequality with identical vector
    my $ne_result = $v1->ne($v2);
    is( $ne_result->at(0), 0, 'identical vectors: element at 0 is not unequal' );
    is( $ne_result->at(1), 0, 'identical vectors: element at 1 is not unequal' );
    is( $ne_result->at(2), 0, 'identical vectors: element at 2 is not unequal' );
    is( $ne_result->at(3), 0, 'identical vectors: element at 3 is not unequal' );

    # Test inequality with different vector
    my $ne_result2 = $v1->ne($v3);
    is( $ne_result2->at(0), 0, 'different vectors: element at 0 is not unequal' );
    is( $ne_result2->at(1), 0, 'different vectors: element at 1 is not unequal' );
    is( $ne_result2->at(2), 0, 'different vectors: element at 2 is not unequal' );
    is( $ne_result2->at(3), 1, 'different vectors: element at 3 is unequal' );
});

subtest('lt method - less than comparison with scalar', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );

    # Test less than with scalar
    my $lt_result = $v->lt(3);
    isa_ok( $lt_result, 'Vector', 'lt returns a Vector' );
    is( $lt_result->at(0), 1, 'element at 0: 1 < 3 is true (1)' );
    is( $lt_result->at(1), 1, 'element at 1: 2 < 3 is true (1)' );
    is( $lt_result->at(2), 0, 'element at 2: 3 < 3 is false (empty string)' );
    is( $lt_result->at(3), 0, 'element at 3: 4 < 3 is false (empty string)' );
});

subtest('lt method - less than comparison with vector', sub {
    my $v1 = Vector->initialize(4, [1, 2, 3, 4] );
    my $v2 = Vector->initialize(4, [2, 3, 4, 5] );

    # Test less than with vector
    my $lt_result = $v1->lt($v2);
    isa_ok( $lt_result, 'Vector', 'lt returns a Vector' );
    is( $lt_result->at(0), 1, 'element at 0: 1 < 2 is true (1)' );
    is( $lt_result->at(1), 1, 'element at 1: 2 < 3 is true (1)' );
    is( $lt_result->at(2), 1, 'element at 2: 3 < 4 is true (1)' );
    is( $lt_result->at(3), 1, 'element at 3: 4 < 5 is true (1)' );
});

subtest('le method - less than or equal comparison with scalar', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );

    # Test less than or equal with scalar
    my $le_result = $v->le(3);
    isa_ok( $le_result, 'Vector', 'le returns a Vector' );
    is( $le_result->at(0), 1, 'element at 0: 1 <= 3 is true (1)' );
    is( $le_result->at(1), 1, 'element at 1: 2 <= 3 is true (1)' );
    is( $le_result->at(2), 1, 'element at 2: 3 <= 3 is true (1)' );
    is( $le_result->at(3), 0, 'element at 3: 4 <= 3 is false (empty string)' );
});

subtest('gt method - greater than comparison with scalar', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );

    # Test greater than with scalar
    my $gt_result = $v->gt(2);
    isa_ok( $gt_result, 'Vector', 'gt returns a Vector' );
    is( $gt_result->at(0), 0, 'element at 0: 1 > 2 is false (empty string)' );
    is( $gt_result->at(1), 0, 'element at 1: 2 > 2 is false (empty string)' );
    is( $gt_result->at(2), 1, 'element at 2: 3 > 2 is true (1)' );
    is( $gt_result->at(3), 1, 'element at 3: 4 > 2 is true (1)' );
});

subtest('ge method - greater than or equal comparison with scalar', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );

    # Test greater than or equal with scalar
    my $ge_result = $v->ge(2);
    isa_ok( $ge_result, 'Vector', 'ge returns a Vector' );
    is( $ge_result->at(0), 0, 'element at 0: 1 >= 2 is false (empty string)' );
    is( $ge_result->at(1), 1, 'element at 1: 2 >= 2 is true (1)' );
    is( $ge_result->at(2), 1, 'element at 2: 3 >= 2 is true (1)' );
    is( $ge_result->at(3), 1, 'element at 3: 4 >= 2 is true (1)' );
});

subtest('cmp method - comparison with scalar', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );

    # Test comparison with scalar
    my $cmp_result = $v->cmp(2);
    isa_ok( $cmp_result, 'Vector', 'cmp returns a Vector' );
    is( $cmp_result->at(0), -1, 'element at 0: 1 <=> 2 is -1' );
    is( $cmp_result->at(1), 0, 'element at 1: 2 <=> 2 is 0' );
    is( $cmp_result->at(2), 1, 'element at 2: 3 <=> 2 is 1' );
    is( $cmp_result->at(3), 1, 'element at 3: 4 <=> 2 is 1' );
});

subtest('cmp method - comparison with vector', sub {
    my $v1 = Vector->initialize(4, [1, 2, 3, 4] );
    my $v2 = Vector->initialize(4, [2, 2, 2, 5] );

    # Test comparison with vector
    my $cmp_result = $v1->cmp($v2);
    isa_ok( $cmp_result, 'Vector', 'cmp returns a Vector' );
    is( $cmp_result->at(0), -1, 'element at 0: 1 <=> 2 is -1' );
    is( $cmp_result->at(1), 0, 'element at 1: 2 <=> 2 is 0' );
    is( $cmp_result->at(2), 1, 'element at 2: 3 <=> 2 is 1' );
    is( $cmp_result->at(3), -1, 'element at 3: 4 <=> 5 is -1' );
});

subtest('comparison methods - with floating point numbers', sub {
    my $v = Vector->initialize(4, [1.5, 2.5, 3.5, 4.5] );

    # Test equality with floating point
    my $eq_result = $v->eq(2.5);
    is( $eq_result->at(0), 0, 'floating point equality: 1.5 == 2.5 is false' );
    is( $eq_result->at(1), 1, 'floating point equality: 2.5 == 2.5 is true' );

    # Test less than with floating point
    my $lt_result = $v->lt(3.0);
    is( $lt_result->at(0), 1, 'floating point less than: 1.5 < 3.0 is true' );
    is( $lt_result->at(2), 0, 'floating point less than: 3.5 < 3.0 is false' );

    # Test greater than with floating point
    my $gt_result = $v->gt(2.0);
    is( $gt_result->at(0), 0, 'floating point greater than: 1.5 > 2.0 is false' );
    is( $gt_result->at(1), 1, 'floating point greater than: 2.5 > 2.0 is true' );
});

subtest('comparison methods - with negative numbers', sub {
    my $v = Vector->initialize(4, [-1, -2, -3, -4] );

    # Test less than with negative numbers
    my $lt_result = $v->lt(-2);
    is( $lt_result->at(0), 0, 'negative less than: -1 < -2 is false' );
    is( $lt_result->at(1), 0, 'negative less than: -2 < -2 is false' );
    is( $lt_result->at(2), 1, 'negative less than: -3 < -2 is true' );
    is( $lt_result->at(3), 1, 'negative less than: -4 < -2 is true' );

    # Test greater than with negative numbers
    my $gt_result = $v->gt(-3);
    is( $gt_result->at(0), 1, 'negative greater than: -1 > -3 is true' );
    is( $gt_result->at(1), 1, 'negative greater than: -2 > -3 is true' );
    is( $gt_result->at(2), 0, 'negative greater than: -3 > -3 is false' );
    is( $gt_result->at(3), 0, 'negative greater than: -4 > -3 is false' );
});

subtest('comparison methods - edge cases', sub {
    # Test with zero vector
    my $zeros = Vector->initialize(4, [0, 0, 0, 0] );
    my $eq_zero = $zeros->eq(0);
    is( $eq_zero->at(0), 1, 'zero vector equality with 0 is true' );
    is( $eq_zero->at(3), 1, 'zero vector equality with 0 is true' );

    # Test with single element
    my $single = Vector->initialize(1, [42] );
    my $eq_single = $single->eq(42);
    is( $eq_single->at(0), 1, 'single element equality is true' );

    my $lt_single = $single->lt(50);
    is( $lt_single->at(0), 1, 'single element less than is true' );

    # Test with larger vector
    my $large = Vector->initialize(5, [1, 2, 3, 4, 5] );
    my $gt_large = $large->gt(3);
    is( $gt_large->at(2), 0, 'large vector: 3 > 3 is false' );
    is( $gt_large->at(4), 1, 'large vector: 5 > 3 is true' );
});
}

say "# 100-vector/190-logical-math.t";
{
subtest('not method - logical not operation', sub {
    my $v = Vector->initialize(4, [1, 0, 2, 0] );
    my $not_result = $v->not;

    isa_ok( $not_result, 'Vector', 'not returns a Vector' );
    is( $not_result->size, 4, 'result has correct size' );
    is( $not_result->at(0), 0, 'element at 0: !1 is 0' );
    is( $not_result->at(1), 1, 'element at 1: !0 is 1' );
    is( $not_result->at(2), 0, 'element at 2: !2 is 0' );
    is( $not_result->at(3), 1, 'element at 3: !0 is 1' );

    # Test with different values
    my $v2 = Vector->initialize(4, [0, 1, 0, 1] );
    my $not_result2 = $v2->not;
    is( $not_result2->at(0), 1, 'element at 0: !0 is 1' );
    is( $not_result2->at(1), 0, 'element at 1: !1 is 0' );
    is( $not_result2->at(2), 1, 'element at 2: !0 is 1' );
    is( $not_result2->at(3), 0, 'element at 3: !1 is 0' );
});

subtest('not method - with floating point numbers', sub {
    my $v = Vector->initialize(4, [0.0, 1.5, 0.0, 2.5] );
    my $not_result = $v->not;

    is( $not_result->at(0), 1, 'floating point: !0.0 is 1' );
    is( $not_result->at(1), 0, 'floating point: !1.5 is 0' );
    is( $not_result->at(2), 1, 'floating point: !0.0 is 1' );
    is( $not_result->at(3), 0, 'floating point: !2.5 is 0' );
});

subtest('not method - with negative numbers', sub {
    my $v = Vector->initialize(4, [0, -1, 0, -2] );
    my $not_result = $v->not;

    is( $not_result->at(0), 1, 'negative: !0 is 1' );
    is( $not_result->at(1), 0, 'negative: !(-1) is 0' );
    is( $not_result->at(2), 1, 'negative: !0 is 1' );
    is( $not_result->at(3), 0, 'negative: !(-2) is 0' );
});

subtest('min method - minimum with scalar', sub {
    my $v = Vector->initialize(4, [5, 2, 8, 1] );
    my $min_result = $v->min(3);

    isa_ok( $min_result, 'Vector', 'min returns a Vector' );
    is( $min_result->size, 4, 'result has correct size' );
    is( $min_result->at(0), 3, 'element at 0: min(5, 3) is 3' );
    is( $min_result->at(1), 2, 'element at 1: min(2, 3) is 2' );
    is( $min_result->at(2), 3, 'element at 2: min(8, 3) is 3' );
    is( $min_result->at(3), 1, 'element at 3: min(1, 3) is 1' );
});

subtest('min method - minimum with vector', sub {
    my $v1 = Vector->initialize(4, [5, 2, 8, 1] );
    my $v2 = Vector->initialize(4, [3, 4, 2, 6] );
    my $min_result = $v1->min($v2);

    isa_ok( $min_result, 'Vector', 'min returns a Vector' );
    is( $min_result->at(0), 3, 'element at 0: min(5, 3) is 3' );
    is( $min_result->at(1), 2, 'element at 1: min(2, 4) is 2' );
    is( $min_result->at(2), 2, 'element at 2: min(8, 2) is 2' );
    is( $min_result->at(3), 1, 'element at 3: min(1, 6) is 1' );
});

subtest('max method - maximum with scalar', sub {
    my $v = Vector->initialize(4, [5, 2, 8, 1] );
    my $max_result = $v->max(3);

    isa_ok( $max_result, 'Vector', 'max returns a Vector' );
    is( $max_result->size, 4, 'result has correct size' );
    is( $max_result->at(0), 5, 'element at 0: max(5, 3) is 5' );
    is( $max_result->at(1), 3, 'element at 1: max(2, 3) is 3' );
    is( $max_result->at(2), 8, 'element at 2: max(8, 3) is 8' );
    is( $max_result->at(3), 3, 'element at 3: max(1, 3) is 3' );
});

subtest('max method - maximum with vector', sub {
    my $v1 = Vector->initialize(4, [5, 2, 8, 1] );
    my $v2 = Vector->initialize(4, [3, 4, 2, 6] );
    my $max_result = $v1->max($v2);

    isa_ok( $max_result, 'Vector', 'max returns a Vector' );
    is( $max_result->at(0), 5, 'element at 0: max(5, 3) is 5' );
    is( $max_result->at(1), 4, 'element at 1: max(2, 4) is 4' );
    is( $max_result->at(2), 8, 'element at 2: max(8, 2) is 8' );
    is( $max_result->at(3), 6, 'element at 3: max(1, 6) is 6' );
});

subtest('trunc method - truncation operation', sub {
    my $v = Vector->initialize(4, [1.7, 2.3, 3.9, 4.1] );
    my $trunc_result = $v->trunc;

    isa_ok( $trunc_result, 'Vector', 'trunc returns a Vector' );
    is( $trunc_result->size, 4, 'result has correct size' );
    is( $trunc_result->at(0), 1, 'element at 0: trunc(1.7) is 1' );
    is( $trunc_result->at(1), 2, 'element at 1: trunc(2.3) is 2' );
    is( $trunc_result->at(2), 3, 'element at 2: trunc(3.9) is 3' );
    is( $trunc_result->at(3), 4, 'element at 3: trunc(4.1) is 4' );

    # Test with negative numbers
    my $v2 = Vector->initialize(4, [-1.7, -2.3, -3.9, -4.1] );
    my $trunc_result2 = $v2->trunc;
    is( $trunc_result2->at(0), -1, 'negative: trunc(-1.7) is -1' );
    is( $trunc_result2->at(1), -2, 'negative: trunc(-2.3) is -2' );
    is( $trunc_result2->at(2), -3, 'negative: trunc(-3.9) is -3' );
    is( $trunc_result2->at(3), -4, 'negative: trunc(-4.1) is -4' );
});

subtest('trunc method - with integers', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );
    my $trunc_result = $v->trunc;

    is( $trunc_result->at(0), 1, 'integer: trunc(1) is 1' );
    is( $trunc_result->at(1), 2, 'integer: trunc(2) is 2' );
    is( $trunc_result->at(2), 3, 'integer: trunc(3) is 3' );
    is( $trunc_result->at(3), 4, 'integer: trunc(4) is 4' );
});

subtest('abs method - absolute value operation', sub {
    my $v = Vector->initialize(4, [-1, 2, -3, 4] );
    my $abs_result = $v->abs;

    isa_ok( $abs_result, 'Vector', 'abs returns a Vector' );
    is( $abs_result->size, 4, 'result has correct size' );
    is( $abs_result->at(0), 1, 'element at 0: abs(-1) is 1' );
    is( $abs_result->at(1), 2, 'element at 1: abs(2) is 2' );
    is( $abs_result->at(2), 3, 'element at 2: abs(-3) is 3' );
    is( $abs_result->at(3), 4, 'element at 3: abs(4) is 4' );

    # Test with all negative numbers
    my $v2 = Vector->initialize(4, [-1, -2, -3, -4] );
    my $abs_result2 = $v2->abs;
    is( $abs_result2->at(0), 1, 'all negative: abs(-1) is 1' );
    is( $abs_result2->at(1), 2, 'all negative: abs(-2) is 2' );
    is( $abs_result2->at(2), 3, 'all negative: abs(-3) is 3' );
    is( $abs_result2->at(3), 4, 'all negative: abs(-4) is 4' );
});

subtest('abs method - with floating point numbers', sub {
    my $v = Vector->initialize(4, [-1.5, 2.5, -3.5, 4.5] );
    my $abs_result = $v->abs;

    is( $abs_result->at(0), 1.5, 'floating point: abs(-1.5) is 1.5' );
    is( $abs_result->at(1), 2.5, 'floating point: abs(2.5) is 2.5' );
    is( $abs_result->at(2), 3.5, 'floating point: abs(-3.5) is 3.5' );
    is( $abs_result->at(3), 4.5, 'floating point: abs(4.5) is 4.5' );
});

subtest('logical and math methods - edge cases', sub {
    # Test with zero vector
    my $zeros = Vector->initialize(4, [0, 0, 0, 0] );
    my $not_zeros = $zeros->not;
    is( $not_zeros->at(0), 1, 'zero vector: !0 is 1' );
    is( $not_zeros->at(3), 1, 'zero vector: !0 is 1' );

    my $abs_zeros = $zeros->abs;
    is( $abs_zeros->at(0), 0, 'zero vector: abs(0) is 0' );

    my $trunc_zeros = $zeros->trunc;
    is( $trunc_zeros->at(0), 0, 'zero vector: trunc(0) is 0' );

    # Test with single element
    my $single = Vector->initialize(1, [42] );
    my $not_single = $single->not;
    is( $not_single->at(0), 0, 'single element: !42 is 0' );

    my $abs_single = $single->abs;
    is( $abs_single->at(0), 42, 'single element: abs(42) is 42' );

    my $trunc_single = $single->trunc;
    is( $trunc_single->at(0), 42, 'single element: trunc(42) is 42' );

    # Test min/max with single element
    my $min_single = $single->min(50);
    is( $min_single->at(0), 42, 'single element: min(42, 50) is 42' );

    my $max_single = $single->max(30);
    is( $max_single->at(0), 42, 'single element: max(42, 30) is 42' );
});

subtest('logical and math methods - with larger vectors', sub {
    my $v = Vector->initialize(5, [1, 0, 2, 0, 3] );

    # Test not with larger vector
    my $not_result = $v->not;
    is( $not_result->at(0), 0, 'larger vector: !1 is 0' );
    is( $not_result->at(1), 1, 'larger vector: !0 is 1' );
    is( $not_result->at(2), 0, 'larger vector: !2 is 0' );
    is( $not_result->at(3), 1, 'larger vector: !0 is 1' );
    is( $not_result->at(4), 0, 'larger vector: !3 is 0' );

    # Test min with larger vector
    my $min_result = $v->min(2);
    is( $min_result->at(0), 1, 'larger vector: min(1, 2) is 1' );
    is( $min_result->at(1), 0, 'larger vector: min(0, 2) is 0' );
    is( $min_result->at(2), 2, 'larger vector: min(2, 2) is 2' );
    is( $min_result->at(3), 0, 'larger vector: min(0, 2) is 0' );
    is( $min_result->at(4), 2, 'larger vector: min(3, 2) is 2' );

    # Test max with larger vector
    my $max_result = $v->max(2);
    is( $max_result->at(0), 2, 'larger vector: max(1, 2) is 2' );
    is( $max_result->at(1), 2, 'larger vector: max(0, 2) is 2' );
    is( $max_result->at(2), 2, 'larger vector: max(2, 2) is 2' );
    is( $max_result->at(3), 2, 'larger vector: max(0, 2) is 2' );
    is( $max_result->at(4), 3, 'larger vector: max(3, 2) is 3' );
});
}
say "1..$tests";
