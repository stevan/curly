# grey-static's numeric classes: Matrix, a tensor of two dimensions, with its tests, from stevan/grey-static
# (a2f7ad5), lib/grey/static/datatypes/numeric/ (Tensor, Scalar, Vector,
# Matrix and Tensor::Ops), and t/grey/static/05-datatypes/ (200-matrix).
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

say "# 200-matrix/210-access.t";
{
my $matrix = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

subtest('at method - accessing elements by coordinates', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Test accessing elements
    is( $m->at(0, 0), 1, 'at(0,0) returns first element' );
    is( $m->at(0, 1), 2, 'at(0,1) returns second element' );
    is( $m->at(0, 2), 3, 'at(0,2) returns third element' );
    is( $m->at(1, 0), 4, 'at(1,0) returns fourth element' );
    is( $m->at(1, 1), 5, 'at(1,1) returns fifth element' );
    is( $m->at(1, 2), 6, 'at(1,2) returns sixth element' );
    is( $m->at(2, 0), 7, 'at(2,0) returns seventh element' );
    is( $m->at(2, 1), 8, 'at(2,1) returns eighth element' );
    is( $m->at(2, 2), 9, 'at(2,2) returns ninth element' );

    # Test with different data types
    my $m2 = Matrix->new( shape => [2, 2], data => [3.14, -5.2, 0.5, 1.7] );
    is( $m2->at(0, 0), 3.14, 'at(0,0) works with floating point numbers' );
    is( $m2->at(0, 1), -5.2, 'at(0,1) works with negative numbers' );
    is( $m2->at(1, 0), 0.5, 'at(1,0) works with decimal numbers' );
    is( $m2->at(1, 1), 1.7, 'at(1,1) works with floating point numbers' );
});

subtest('at method - edge cases and error conditions', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test accessing out of bounds (should return undef or cause error)
    throws_ok(sub { $m->at(2, 0) }, 'at(2,0) on 2x2 matrix should cause error');

    throws_ok(sub { $m->at(0, 2) }, 'at(0,2) on 2x2 matrix should cause error');

    throws_ok(sub { $m->at(-1, 0) }, 'at(-1,0) should cause error');

    throws_ok(sub { $m->at(0, -1) }, 'at(0,-1) should cause error');
});

subtest('row_vector_at method - extracting row vectors', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Test extracting first row [1, 2, 3]
    my $row0 = $m->row_vector_at(0);
    isa_ok( $row0, 'Vector', 'row_vector_at returns a Vector' );
    is( $row0->size, 3, 'row vector has correct size' );
    is( $row0->at(0), 1, 'first element of row 0' );
    is( $row0->at(1), 2, 'second element of row 0' );
    is( $row0->at(2), 3, 'third element of row 0' );

    # Test extracting second row [4, 5, 6]
    my $row1 = $m->row_vector_at(1);
    isa_ok( $row1, 'Vector', 'row_vector_at returns a Vector' );
    is( $row1->size, 3, 'row vector has correct size' );
    is( $row1->at(0), 4, 'first element of row 1' );
    is( $row1->at(1), 5, 'second element of row 1' );
    is( $row1->at(2), 6, 'third element of row 1' );

    # Test extracting third row [7, 8, 9]
    my $row2 = $m->row_vector_at(2);
    isa_ok( $row2, 'Vector', 'row_vector_at returns a Vector' );
    is( $row2->size, 3, 'row vector has correct size' );
    is( $row2->at(0), 7, 'first element of row 2' );
    is( $row2->at(1), 8, 'second element of row 2' );
    is( $row2->at(2), 9, 'third element of row 2' );
});

subtest('row_vector_at method - with different matrix sizes', sub {
    # Test with 2x3 matrix
    my $m1 = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );

    my $row0 = $m1->row_vector_at(0);
    is( $row0->size, 3, 'row vector from 2x3 matrix has size 3' );
    is( $row0->at(0), 1, 'first element of row 0' );
    is( $row0->at(1), 2, 'second element of row 0' );
    is( $row0->at(2), 3, 'third element of row 0' );

    my $row1 = $m1->row_vector_at(1);
    is( $row1->size, 3, 'row vector from 2x3 matrix has size 3' );
    is( $row1->at(0), 4, 'first element of row 1' );
    is( $row1->at(1), 5, 'second element of row 1' );
    is( $row1->at(2), 6, 'third element of row 1' );

    # Test with 3x2 matrix
    my $m2 = Matrix->new( shape => [3, 2], data => [1, 2, 3, 4, 5, 6] );

    my $row0_2 = $m2->row_vector_at(0);
    is( $row0_2->size, 2, 'row vector from 3x2 matrix has size 2' );
    is( $row0_2->at(0), 1, 'first element of row 0' );
    is( $row0_2->at(1), 2, 'second element of row 0' );
});

subtest('row_vector_at method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );

    my $row0 = $m->row_vector_at(0);
    is( $row0->at(0), 1.5, 'first element of row 0 with floating point' );
    is( $row0->at(1), 2.5, 'second element of row 0 with floating point' );

    my $row1 = $m->row_vector_at(1);
    is( $row1->at(0), 3.5, 'first element of row 1 with floating point' );
    is( $row1->at(1), 4.5, 'second element of row 1 with floating point' );
});

subtest('col_vector_at method - extracting column vectors', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Test extracting first column [1, 4, 7]
    my $col0 = $m->col_vector_at(0);
    isa_ok( $col0, 'Vector', 'col_vector_at returns a Vector' );
    is( $col0->size, 3, 'column vector has correct size' );
    is( $col0->at(0), 1, 'first element of column 0' );
    is( $col0->at(1), 4, 'second element of column 0' );
    is( $col0->at(2), 7, 'third element of column 0' );

    # Test extracting second column [2, 5, 8]
    my $col1 = $m->col_vector_at(1);
    isa_ok( $col1, 'Vector', 'col_vector_at returns a Vector' );
    is( $col1->size, 3, 'column vector has correct size' );
    is( $col1->at(0), 2, 'first element of column 1' );
    is( $col1->at(1), 5, 'second element of column 1' );
    is( $col1->at(2), 8, 'third element of column 1' );

    # Test extracting third column [3, 6, 9]
    my $col2 = $m->col_vector_at(2);
    isa_ok( $col2, 'Vector', 'col_vector_at returns a Vector' );
    is( $col2->size, 3, 'column vector has correct size' );
    is( $col2->at(0), 3, 'first element of column 2' );
    is( $col2->at(1), 6, 'second element of column 2' );
    is( $col2->at(2), 9, 'third element of column 2' );
});

subtest('col_vector_at method - with different matrix sizes', sub {
    # Test with 2x3 matrix
    my $m1 = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );

    my $col0 = $m1->col_vector_at(0);
    is( $col0->size, 2, 'column vector from 2x3 matrix has size 2' );
    is( $col0->at(0), 1, 'first element of column 0' );
    is( $col0->at(1), 4, 'second element of column 0' );

    my $col1 = $m1->col_vector_at(1);
    is( $col1->size, 2, 'column vector from 2x3 matrix has size 2' );
    is( $col1->at(0), 2, 'first element of column 1' );
    is( $col1->at(1), 5, 'second element of column 1' );

    my $col2 = $m1->col_vector_at(2);
    is( $col2->size, 2, 'column vector from 2x3 matrix has size 2' );
    is( $col2->at(0), 3, 'first element of column 2' );
    is( $col2->at(1), 6, 'second element of column 2' );

    # Test with 3x2 matrix
    my $m2 = Matrix->new( shape => [3, 2], data => [1, 2, 3, 4, 5, 6] );

    my $col0_2 = $m2->col_vector_at(0);
    is( $col0_2->size, 3, 'column vector from 3x2 matrix has size 3' );
    is( $col0_2->at(0), 1, 'first element of column 0' );
    is( $col0_2->at(1), 3, 'second element of column 0' );
    is( $col0_2->at(2), 5, 'third element of column 0' );
});

subtest('col_vector_at method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );

    my $col0 = $m->col_vector_at(0);
    is( $col0->at(0), 1.5, 'first element of column 0 with floating point' );
    is( $col0->at(1), 3.5, 'second element of column 0 with floating point' );

    my $col1 = $m->col_vector_at(1);
    is( $col1->at(0), 2.5, 'first element of column 1 with floating point' );
    is( $col1->at(1), 4.5, 'second element of column 1 with floating point' );
});

subtest('access methods - edge cases', sub {
    # Test with single element matrix
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    is( $single->at(0, 0), 42, 'single element matrix access' );

    my $row = $single->row_vector_at(0);
    is( $row->size, 1, 'row vector from single element matrix has size 1' );
    is( $row->at(0), 42, 'row vector element is correct' );

    my $col = $single->col_vector_at(0);
    is( $col->size, 1, 'column vector from single element matrix has size 1' );
    is( $col->at(0), 42, 'column vector element is correct' );

    # Test with zero matrix
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    is( $zeros->at(0, 0), 0, 'zero matrix element access' );

    my $zero_row = $zeros->row_vector_at(0);
    is( $zero_row->at(0), 0, 'zero matrix row vector element' );
    is( $zero_row->at(1), 0, 'zero matrix row vector element' );

    my $zero_col = $zeros->col_vector_at(0);
    is( $zero_col->at(0), 0, 'zero matrix column vector element' );
    is( $zero_col->at(1), 0, 'zero matrix column vector element' );
});
}

say "# 200-matrix/220-constructors.t";
{
my $matrix = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

subtest('initialize method - basic initialization', sub {
    my $m = Matrix->initialize([2, 3], 0);

    isa_ok( $m, 'Matrix', 'initialize returns a Matrix' );
    is( $m->rows, 2, 'matrix has correct number of rows' );
    is( $m->cols, 3, 'matrix has correct number of columns' );
    is( $m->size, 6, 'matrix has correct total size' );

    # Check all elements are initialized to 0
    for my $i (0..1) {
        for my $j (0..2) {
            is( $m->at($i, $j), 0, "element at ($i,$j) is 0" );
        }
    }
});

subtest('initialize method - with different initial values', sub {
    my $m1 = Matrix->initialize([3, 2], 5);

    isa_ok( $m1, 'Matrix', 'initialize returns a Matrix' );
    is( $m1->rows, 3, 'matrix has correct number of rows' );
    is( $m1->cols, 2, 'matrix has correct number of columns' );

    # Check all elements are initialized to 5
    for my $i (0..2) {
        for my $j (0..1) {
            is( $m1->at($i, $j), 5, "element at ($i,$j) is 5" );
        }
    }

    my $m2 = Matrix->initialize([2, 2], -1);

    # Check all elements are initialized to -1
    for my $i (0..1) {
        for my $j (0..1) {
            is( $m2->at($i, $j), -1, "element at ($i,$j) is -1" );
        }
    }
});

subtest('initialize method - with floating point initial values', sub {
    my $m = Matrix->initialize([2, 3], 3.14);

    isa_ok( $m, 'Matrix', 'initialize returns a Matrix' );

    # Check all elements are initialized to 3.14
    for my $i (0..1) {
        for my $j (0..2) {
            is( $m->at($i, $j), 3.14, "element at ($i,$j) is 3.14" );
        }
    }
});

subtest('construct method - basic construction with function', sub {
    my $m = Matrix->construct([2, 2], sub (@arg) { $arg[0] + $arg[1] });

    isa_ok( $m, 'Matrix', 'construct returns a Matrix' );
    is( $m->rows, 2, 'matrix has correct number of rows' );
    is( $m->cols, 2, 'matrix has correct number of columns' );

    # Check elements: (0,0)=0, (0,1)=1, (1,0)=1, (1,1)=2
    is( $m->at(0, 0), 0, 'element at (0,0) is 0' );
    is( $m->at(0, 1), 1, 'element at (0,1) is 1' );
    is( $m->at(1, 0), 1, 'element at (1,0) is 1' );
    is( $m->at(1, 1), 2, 'element at (1,1) is 2' );
});

subtest('construct method - with multiplication function', sub {
    my $m = Matrix->construct([3, 3], sub (@arg) { $arg[0] * $arg[1] });

    isa_ok( $m, 'Matrix', 'construct returns a Matrix' );
    is( $m->rows, 3, 'matrix has correct number of rows' );
    is( $m->cols, 3, 'matrix has correct number of columns' );

    # Check elements: (i,j) = i * j
    is( $m->at(0, 0), 0, 'element at (0,0) is 0' );
    is( $m->at(0, 1), 0, 'element at (0,1) is 0' );
    is( $m->at(0, 2), 0, 'element at (0,2) is 0' );
    is( $m->at(1, 0), 0, 'element at (1,0) is 0' );
    is( $m->at(1, 1), 1, 'element at (1,1) is 1' );
    is( $m->at(1, 2), 2, 'element at (1,2) is 2' );
    is( $m->at(2, 0), 0, 'element at (2,0) is 0' );
    is( $m->at(2, 1), 2, 'element at (2,1) is 2' );
    is( $m->at(2, 2), 4, 'element at (2,2) is 4' );
});

subtest('eye method - identity matrix construction', sub {
    my $eye2 = Matrix->eye(2);

    isa_ok( $eye2, 'Matrix', 'eye returns a Matrix' );
    is( $eye2->rows, 2, '2x2 identity matrix has 2 rows' );
    is( $eye2->cols, 2, '2x2 identity matrix has 2 columns' );

    # Check identity matrix properties
    is( $eye2->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $eye2->at(0, 1), 0, 'element at (0,1) is 0' );
    is( $eye2->at(1, 0), 0, 'element at (1,0) is 0' );
    is( $eye2->at(1, 1), 1, 'element at (1,1) is 1' );
});

subtest('eye method - larger identity matrices', sub {
    my $eye3 = Matrix->eye(3);

    isa_ok( $eye3, 'Matrix', 'eye returns a Matrix' );
    is( $eye3->rows, 3, '3x3 identity matrix has 3 rows' );
    is( $eye3->cols, 3, '3x3 identity matrix has 3 columns' );

    # Check diagonal elements are 1, off-diagonal are 0
    for my $i (0..2) {
        for my $j (0..2) {
            if ($i == $j) {
                is( $eye3->at($i, $j), 1, "diagonal element at ($i,$j) is 1" );
            } else {
                is( $eye3->at($i, $j), 0, "off-diagonal element at ($i,$j) is 0" );
            }
        }
    }

    my $eye4 = Matrix->eye(4);

    isa_ok( $eye4, 'Matrix', 'eye returns a Matrix' );
    is( $eye4->rows, 4, '4x4 identity matrix has 4 rows' );
    is( $eye4->cols, 4, '4x4 identity matrix has 4 columns' );

    # Check diagonal elements are 1, off-diagonal are 0
    for my $i (0..3) {
        for my $j (0..3) {
            if ($i == $j) {
                is( $eye4->at($i, $j), 1, "diagonal element at ($i,$j) is 1" );
            } else {
                is( $eye4->at($i, $j), 0, "off-diagonal element at ($i,$j) is 0" );
            }
        }
    }
});

subtest('eye method - single element identity matrix', sub {
    my $eye1 = Matrix->eye(1);

    isa_ok( $eye1, 'Matrix', 'eye returns a Matrix' );
    is( $eye1->rows, 1, '1x1 identity matrix has 1 row' );
    is( $eye1->cols, 1, '1x1 identity matrix has 1 column' );
    is( $eye1->at(0, 0), 1, 'single element is 1' );
});

subtest('diagonal method - basic diagonal matrix construction', sub {
    my $v = Vector->initialize(3, [2, 3, 4] );
    my $diag = Matrix->diagonal($v);

    isa_ok( $diag, 'Matrix', 'diagonal returns a Matrix' );
    is( $diag->rows, 3, 'diagonal matrix has 3 rows' );
    is( $diag->cols, 3, 'diagonal matrix has 3 columns' );

    # Check diagonal elements
    is( $diag->at(0, 0), 2, 'diagonal element at (0,0) is 2' );
    is( $diag->at(1, 1), 3, 'diagonal element at (1,1) is 3' );
    is( $diag->at(2, 2), 4, 'diagonal element at (2,2) is 4' );

    # Check off-diagonal elements are 0
    is( $diag->at(0, 1), 0, 'off-diagonal element at (0,1) is 0' );
    is( $diag->at(0, 2), 0, 'off-diagonal element at (0,2) is 0' );
    is( $diag->at(1, 0), 0, 'off-diagonal element at (1,0) is 0' );
    is( $diag->at(1, 2), 0, 'off-diagonal element at (1,2) is 0' );
    is( $diag->at(2, 0), 0, 'off-diagonal element at (2,0) is 0' );
    is( $diag->at(2, 1), 0, 'off-diagonal element at (2,1) is 0' );
});

subtest('diagonal method - with different vector sizes', sub {
    my $v2 = Vector->initialize(2, [5, 10] );
    my $diag2 = Matrix->diagonal($v2);

    isa_ok( $diag2, 'Matrix', 'diagonal returns a Matrix' );
    is( $diag2->rows, 2, '2x2 diagonal matrix has 2 rows' );
    is( $diag2->cols, 2, '2x2 diagonal matrix has 2 columns' );

    is( $diag2->at(0, 0), 5, 'diagonal element at (0,0) is 5' );
    is( $diag2->at(1, 1), 10, 'diagonal element at (1,1) is 10' );
    is( $diag2->at(0, 1), 0, 'off-diagonal element at (0,1) is 0' );
    is( $diag2->at(1, 0), 0, 'off-diagonal element at (1,0) is 0' );

    my $v4 = Vector->initialize(4, [1, 2, 3, 4] );
    my $diag4 = Matrix->diagonal($v4);

    isa_ok( $diag4, 'Matrix', 'diagonal returns a Matrix' );
    is( $diag4->rows, 4, '4x4 diagonal matrix has 4 rows' );
    is( $diag4->cols, 4, '4x4 diagonal matrix has 4 columns' );

    for my $i (0..3) {
        is( $diag4->at($i, $i), $i + 1, "diagonal element at ($i,$i) is " . ($i + 1) );
    }
});

subtest('diagonal method - with floating point numbers', sub {
    my $v = Vector->initialize(2, [1.5, 2.5] );
    my $diag = Matrix->diagonal($v);

    isa_ok( $diag, 'Matrix', 'diagonal returns a Matrix' );

    is( $diag->at(0, 0), 1.5, 'diagonal element at (0,0) is 1.5' );
    is( $diag->at(1, 1), 2.5, 'diagonal element at (1,1) is 2.5' );
    is( $diag->at(0, 1), 0, 'off-diagonal element at (0,1) is 0' );
    is( $diag->at(1, 0), 0, 'off-diagonal element at (1,0) is 0' );
});

subtest('diagonal method - with negative numbers', sub {
    my $v = Vector->initialize(3, [ -1, 2, -3] );
    my $diag = Matrix->diagonal($v);

    isa_ok( $diag, 'Matrix', 'diagonal returns a Matrix' );

    is( $diag->at(0, 0), -1, 'diagonal element at (0,0) is -1' );
    is( $diag->at(1, 1), 2, 'diagonal element at (1,1) is 2' );
    is( $diag->at(2, 2), -3, 'diagonal element at (2,2) is -3' );

    # Check off-diagonal elements are still 0
    is( $diag->at(0, 1), 0, 'off-diagonal element at (0,1) is 0' );
    is( $diag->at(1, 0), 0, 'off-diagonal element at (1,0) is 0' );
});

subtest('constructor methods - edge cases', sub {
    # Test with zero-sized matrix (should this be allowed?)
    # Note: This might cause issues, but let's test the behavior

    # Test with single element
    my $single = Matrix->initialize([1, 1], 42);
    is( $single->at(0, 0), 42, 'single element matrix initialization' );

    my $single_eye = Matrix->eye(1);
    is( $single_eye->at(0, 0), 1, 'single element identity matrix' );

    my $single_vec = Vector->initialize(1, [99] );
    my $single_diag = Matrix->diagonal($single_vec);
    is( $single_diag->at(0, 0), 99, 'single element diagonal matrix' );
});
}

say "# 200-matrix/230-operations.t";
{
my $matrix = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

subtest('matrix_multiply method - basic matrix-matrix multiplication', sub {
    # Create two 2x2 matrices
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [5, 6, 7, 8] );

    # Matrix multiplication: [[1,2],[3,4]] * [[5,6],[7,8]]
    # Result should be [[1*5+2*7, 1*6+2*8], [3*5+4*7, 3*6+4*8]] = [[19,22],[43,50]]
    my $result = $m1->matrix_multiply($m2);

    isa_ok( $result, 'Matrix', 'matrix_multiply returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 2, 'result matrix has 2 columns' );
    is( $result->at(0, 0), 19, 'element at (0,0) is 19' );
    is( $result->at(0, 1), 22, 'element at (0,1) is 22' );
    is( $result->at(1, 0), 43, 'element at (1,0) is 43' );
    is( $result->at(1, 1), 50, 'element at (1,1) is 50' );
});

subtest('matrix_multiply method - with different matrix sizes', sub {
    # 2x3 matrix * 3x2 matrix = 2x2 matrix
    my $m1 = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );
    my $m2 = Matrix->new( shape => [3, 2], data => [7, 8, 9, 10, 11, 12] );

    # [[1,2,3],[4,5,6]] * [[7,8],[9,10],[11,12]]
    # Result: [[1*7+2*9+3*11, 1*8+2*10+3*12], [4*7+5*9+6*11, 4*8+5*10+6*12]]
    # = [[58,64],[139,154]]
    my $result = $m1->matrix_multiply($m2);

    isa_ok( $result, 'Matrix', 'matrix_multiply returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 2, 'result matrix has 2 columns' );
    is( $result->at(0, 0), 58, 'element at (0,0) is 58' );
    is( $result->at(0, 1), 64, 'element at (0,1) is 64' );
    is( $result->at(1, 0), 139, 'element at (1,0) is 139' );
    is( $result->at(1, 1), 154, 'element at (1,1) is 154' );

    # 3x2 matrix * 2x4 matrix = 3x4 matrix
    my $m3 = Matrix->new( shape => [3, 2], data => [1, 2, 3, 4, 5, 6] );
    my $m4 = Matrix->new( shape => [2, 4], data => [1, 2, 3, 4, 5, 6, 7, 8] );

    my $result2 = $m3->matrix_multiply($m4);

    isa_ok( $result2, 'Matrix', 'matrix_multiply returns a Matrix' );
    is( $result2->rows, 3, 'result matrix has 3 rows' );
    is( $result2->cols, 4, 'result matrix has 4 columns' );

    # Check first row: [1,2] * [[1,2,3,4],[5,6,7,8]] = [11,14,17,20]
    is( $result2->at(0, 0), 11, 'element at (0,0) is 11' );
    is( $result2->at(0, 1), 14, 'element at (0,1) is 14' );
    is( $result2->at(0, 2), 17, 'element at (0,2) is 17' );
    is( $result2->at(0, 3), 20, 'element at (0,3) is 20' );
});

subtest('matrix_multiply method - with identity matrix', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );
    my $identity = Matrix->eye(3);

    # Matrix * Identity = Matrix
    my $result = $m->matrix_multiply($identity);

    isa_ok( $result, 'Matrix', 'matrix_multiply returns a Matrix' );
    is( $result->rows, 3, 'result matrix has 3 rows' );
    is( $result->cols, 3, 'result matrix has 3 columns' );

    # Check that result equals original matrix
    for my $i (0..2) {
        for my $j (0..2) {
            is( $result->at($i, $j), $m->at($i, $j), "element at ($i,$j) unchanged" );
        }
    }

    # Identity * Matrix = Matrix
    my $result2 = $identity->matrix_multiply($m);

    isa_ok( $result2, 'Matrix', 'matrix_multiply returns a Matrix' );

    # Check that result equals original matrix
    for my $i (0..2) {
        for my $j (0..2) {
            is( $result2->at($i, $j), $m->at($i, $j), "element at ($i,$j) unchanged" );
        }
    }
});

subtest('matrix_multiply method - with diagonal matrix', sub {
    my $v = Vector->initialize(3, [2, 3, 4] );
    my $diagonal = Matrix->diagonal($v);
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Matrix * Diagonal = scaled rows
    my $result = $m->matrix_multiply($diagonal);

    isa_ok( $result, 'Matrix', 'matrix_multiply returns a Matrix' );
    is( $result->rows, 3, 'result matrix has 3 rows' );
    is( $result->cols, 3, 'result matrix has 3 columns' );

    # Check matrix multiplication with diagonal matrix
    # Row 0: [1,2,3] * [[2,0,0],[0,3,0],[0,0,4]] = [2,6,12]
    is( $result->at(0, 0), 2, 'element at (0,0) is 2' );
    is( $result->at(0, 1), 6, 'element at (0,1) is 6' );
    is( $result->at(0, 2), 12, 'element at (0,2) is 12' );

    # Row 1: [4,5,6] * [[2,0,0],[0,3,0],[0,0,4]] = [8,15,24]
    is( $result->at(1, 0), 8, 'element at (1,0) is 8' );
    is( $result->at(1, 1), 15, 'element at (1,1) is 15' );
    is( $result->at(1, 2), 24, 'element at (1,2) is 24' );

    # Row 2: [7,8,9] * [[2,0,0],[0,3,0],[0,0,4]] = [14,24,36]
    is( $result->at(2, 0), 14, 'element at (2,0) is 14' );
    is( $result->at(2, 1), 24, 'element at (2,1) is 24' );
    is( $result->at(2, 2), 36, 'element at (2,2) is 36' );
});

subtest('matrix_multiply method - with zero matrix', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );

    # Matrix * Zero = Zero
    my $result = $m->matrix_multiply($zeros);

    isa_ok( $result, 'Matrix', 'matrix_multiply returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 2, 'result matrix has 2 columns' );

    for my $i (0..1) {
        for my $j (0..1) {
            is( $result->at($i, $j), 0, "element at ($i,$j) is 0" );
        }
    }

    # Zero * Matrix = Zero
    my $result2 = $zeros->matrix_multiply($m);

    isa_ok( $result2, 'Matrix', 'matrix_multiply returns a Matrix' );

    for my $i (0..1) {
        for my $j (0..1) {
            is( $result2->at($i, $j), 0, "element at ($i,$j) is 0" );
        }
    }
});

subtest('matrix_multiply method - with floating point numbers', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );
    my $m2 = Matrix->new( shape => [2, 2], data => [2.0, 3.0, 4.0, 5.0] );

    my $result = $m1->matrix_multiply($m2);

    isa_ok( $result, 'Matrix', 'matrix_multiply returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 2, 'result matrix has 2 columns' );

    # Check elements with floating point precision
    is( $result->at(0, 0), 13.0, 'element at (0,0) is 13.0' );
    is( $result->at(0, 1), 17.0, 'element at (0,1) is 17.0' );
    is( $result->at(1, 0), 25.0, 'element at (1,0) is 25.0' );
    is( $result->at(1, 1), 33.0, 'element at (1,1) is 33.0' );
});

subtest('matrix_multiply method - with vector (delegates to vector)', sub {
    my $m = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );
    my $v = Vector->initialize(3, [2, 3, 4] );

    # Matrix * Vector should delegate to vector's matrix_multiply method
    my $result = $m->matrix_multiply($v);

    isa_ok( $result, 'Vector', 'matrix_multiply with vector returns a Vector' );
    is( $result->size, 2, 'result vector has size 2' );

    # Check elements: [1,2,3]·[2,3,4] = 20, [4,5,6]·[2,3,4] = 47
    is( $result->at(0), 20, 'first element is 20' );
    is( $result->at(1), 47, 'second element is 47' );
});

subtest('shift_horz method - basic horizontal shifting', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Shift right by 1
    my $shifted_right = $m->shift_horz(1);

    isa_ok( $shifted_right, 'Matrix', 'shift_horz returns a Matrix' );
    is( $shifted_right->rows, 3, 'result matrix has 3 rows' );
    is( $shifted_right->cols, 3, 'result matrix has 3 columns' );

    # Check that elements shifted right, with zeros filling from left
    # Original: [[1,2,3],[4,5,6],[7,8,9]]
    # Shifted:  [[0,1,2],[0,4,5],[0,7,8]]
    is( $shifted_right->at(0, 0), 0, 'element at (0,0) is 0' );
    is( $shifted_right->at(0, 1), 1, 'element at (0,1) is 1' );
    is( $shifted_right->at(0, 2), 2, 'element at (0,2) is 2' );
    is( $shifted_right->at(1, 0), 0, 'element at (1,0) is 0' );
    is( $shifted_right->at(1, 1), 4, 'element at (1,1) is 4' );
    is( $shifted_right->at(1, 2), 5, 'element at (1,2) is 5' );
    is( $shifted_right->at(2, 0), 0, 'element at (2,0) is 0' );
    is( $shifted_right->at(2, 1), 7, 'element at (2,1) is 7' );
    is( $shifted_right->at(2, 2), 8, 'element at (2,2) is 8' );
});

subtest('shift_horz method - shift left (negative shift)', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Shift left by 1
    my $shifted_left = $m->shift_horz(-1);

    isa_ok( $shifted_left, 'Matrix', 'shift_horz returns a Matrix' );
    is( $shifted_left->rows, 3, 'result matrix has 3 rows' );
    is( $shifted_left->cols, 3, 'result matrix has 3 columns' );

    # Check that elements shifted left, with zeros filling from right
    # Original: [[1,2,3],[4,5,6],[7,8,9]]
    # Shifted:  [[2,3,0],[5,6,0],[8,9,0]]
    is( $shifted_left->at(0, 0), 2, 'element at (0,0) is 2' );
    is( $shifted_left->at(0, 1), 3, 'element at (0,1) is 3' );
    is( $shifted_left->at(0, 2), 0, 'element at (0,2) is 0' );
    is( $shifted_left->at(1, 0), 5, 'element at (1,0) is 5' );
    is( $shifted_left->at(1, 1), 6, 'element at (1,1) is 6' );
    is( $shifted_left->at(1, 2), 0, 'element at (1,2) is 0' );
    is( $shifted_left->at(2, 0), 8, 'element at (2,0) is 8' );
    is( $shifted_left->at(2, 1), 9, 'element at (2,1) is 9' );
    is( $shifted_left->at(2, 2), 0, 'element at (2,2) is 0' );
});

subtest('shift_horz method - larger shifts', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Shift right by 2
    my $shifted_right2 = $m->shift_horz(2);

    isa_ok( $shifted_right2, 'Matrix', 'shift_horz returns a Matrix' );

    # Check that elements shifted right by 2, with zeros filling from left
    # Original: [[1,2,3],[4,5,6],[7,8,9]]
    # Shifted:  [[0,0,1],[0,0,4],[0,0,7]]
    is( $shifted_right2->at(0, 0), 0, 'element at (0,0) is 0' );
    is( $shifted_right2->at(0, 1), 0, 'element at (0,1) is 0' );
    is( $shifted_right2->at(0, 2), 1, 'element at (0,2) is 1' );
    is( $shifted_right2->at(1, 0), 0, 'element at (1,0) is 0' );
    is( $shifted_right2->at(1, 1), 0, 'element at (1,1) is 0' );
    is( $shifted_right2->at(1, 2), 4, 'element at (1,2) is 4' );
    is( $shifted_right2->at(2, 0), 0, 'element at (2,0) is 0' );
    is( $shifted_right2->at(2, 1), 0, 'element at (2,1) is 0' );
    is( $shifted_right2->at(2, 2), 7, 'element at (2,2) is 7' );

    # Shift left by 2
    my $shifted_left2 = $m->shift_horz(-2);

    isa_ok( $shifted_left2, 'Matrix', 'shift_horz returns a Matrix' );

    # Check that elements shifted left by 2, with zeros filling from right
    # Original: [[1,2,3],[4,5,6],[7,8,9]]
    # Shifted:  [[3,0,0],[6,0,0],[9,0,0]]
    is( $shifted_left2->at(0, 0), 3, 'element at (0,0) is 3' );
    is( $shifted_left2->at(0, 1), 0, 'element at (0,1) is 0' );
    is( $shifted_left2->at(0, 2), 0, 'element at (0,2) is 0' );
    is( $shifted_left2->at(1, 0), 6, 'element at (1,0) is 6' );
    is( $shifted_left2->at(1, 1), 0, 'element at (1,1) is 0' );
    is( $shifted_left2->at(1, 2), 0, 'element at (1,2) is 0' );
    is( $shifted_left2->at(2, 0), 9, 'element at (2,0) is 9' );
    is( $shifted_left2->at(2, 1), 0, 'element at (2,1) is 0' );
    is( $shifted_left2->at(2, 2), 0, 'element at (2,2) is 0' );
});

subtest('shift_horz method - edge cases', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Shift by 0 (no change)
    my $shifted_zero = $m->shift_horz(0);

    isa_ok( $shifted_zero, 'Matrix', 'shift_horz returns a Matrix' );

    # Check that matrix is unchanged
    for my $i (0..1) {
        for my $j (0..1) {
            is( $shifted_zero->at($i, $j), $m->at($i, $j), "element at ($i,$j) unchanged" );
        }
    }

    # Shift by more than matrix width (should result in all zeros)
    my $shifted_all = $m->shift_horz(3);

    isa_ok( $shifted_all, 'Matrix', 'shift_horz returns a Matrix' );

    for my $i (0..1) {
        for my $j (0..1) {
            is( $shifted_all->at($i, $j), 0, "element at ($i,$j) is 0" );
        }
    }

    # Shift left by more than matrix width (should result in all zeros)
    my $shifted_all_left = $m->shift_horz(-3);

    isa_ok( $shifted_all_left, 'Matrix', 'shift_horz returns a Matrix' );

    for my $i (0..1) {
        for my $j (0..1) {
            is( $shifted_all_left->at($i, $j), 0, "element at ($i,$j) is 0" );
        }
    }
});

subtest('shift_horz method - with different matrix sizes', sub {
    # Test with 2x3 matrix
    my $m1 = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );

    my $shifted1 = $m1->shift_horz(1);

    isa_ok( $shifted1, 'Matrix', 'shift_horz returns a Matrix' );
    is( $shifted1->rows, 2, 'result matrix has 2 rows' );
    is( $shifted1->cols, 3, 'result matrix has 3 columns' );

    # Check shifted elements
    is( $shifted1->at(0, 0), 0, 'element at (0,0) is 0' );
    is( $shifted1->at(0, 1), 1, 'element at (0,1) is 1' );
    is( $shifted1->at(0, 2), 2, 'element at (0,2) is 2' );
    is( $shifted1->at(1, 0), 0, 'element at (1,0) is 0' );
    is( $shifted1->at(1, 1), 4, 'element at (1,1) is 4' );
    is( $shifted1->at(1, 2), 5, 'element at (1,2) is 5' );

    # Test with 3x2 matrix
    my $m2 = Matrix->new( shape => [3, 2], data => [1, 2, 3, 4, 5, 6] );

    my $shifted2 = $m2->shift_horz(-1);

    isa_ok( $shifted2, 'Matrix', 'shift_horz returns a Matrix' );
    is( $shifted2->rows, 3, 'result matrix has 3 rows' );
    is( $shifted2->cols, 2, 'result matrix has 2 columns' );

    # Check shifted elements
    is( $shifted2->at(0, 0), 2, 'element at (0,0) is 2' );
    is( $shifted2->at(0, 1), 0, 'element at (0,1) is 0' );
    is( $shifted2->at(1, 0), 4, 'element at (1,0) is 4' );
    is( $shifted2->at(1, 1), 0, 'element at (1,1) is 0' );
    is( $shifted2->at(2, 0), 6, 'element at (2,0) is 6' );
    is( $shifted2->at(2, 1), 0, 'element at (2,1) is 0' );
});
}

say "# 200-matrix/250-math.t";
{
my $matrix = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

subtest('neg method - negation operation', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $negated = $m->neg;

    isa_ok( $negated, 'Matrix', 'neg returns a Matrix' );
    is( $negated->rows, 2, 'result has correct number of rows' );
    is( $negated->cols, 2, 'result has correct number of columns' );
    is( $negated->at(0, 0), -1, 'element at (0,0) negated' );
    is( $negated->at(0, 1), -2, 'element at (0,1) negated' );
    is( $negated->at(1, 0), -3, 'element at (1,0) negated' );
    is( $negated->at(1, 1), -4, 'element at (1,1) negated' );

    # Test with negative numbers
    my $m2 = Matrix->new( shape => [2, 2], data => [-1, -2, -3, -4] );
    my $negated2 = $m2->neg;
    is( $negated2->at(0, 0), 1, 'negating negative gives positive' );
    is( $negated2->at(0, 1), 2, 'negating negative gives positive' );
    is( $negated2->at(1, 0), 3, 'negating negative gives positive' );
    is( $negated2->at(1, 1), 4, 'negating negative gives positive' );

    # Test with mixed signs
    my $m3 = Matrix->new( shape => [2, 2], data => [-1, 2, -3, 4] );
    my $negated3 = $m3->neg;
    is( $negated3->at(0, 0), 1, 'negating -1 gives 1' );
    is( $negated3->at(0, 1), -2, 'negating 2 gives -2' );
    is( $negated3->at(1, 0), 3, 'negating -3 gives 3' );
    is( $negated3->at(1, 1), -4, 'negating 4 gives -4' );
});

subtest('neg method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, -2.5, 3.14, -4.2] );
    my $negated = $m->neg;

    is( $negated->at(0, 0), -1.5, 'negating 1.5 gives -1.5' );
    is( $negated->at(0, 1), 2.5, 'negating -2.5 gives 2.5' );
    is( $negated->at(1, 0), -3.14, 'negating 3.14 gives -3.14' );
    is( $negated->at(1, 1), 4.2, 'negating -4.2 gives 4.2' );
});

subtest('add method - with scalar values', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test addition with scalar
    my $added = $m->add(5);
    isa_ok( $added, 'Matrix', 'add returns a Matrix' );
    is( $added->rows, 2, 'result has correct number of rows' );
    is( $added->cols, 2, 'result has correct number of columns' );
    is( $added->at(0, 0), 6, 'element at (0,0) + 5 = 6' );
    is( $added->at(0, 1), 7, 'element at (0,1) + 5 = 7' );
    is( $added->at(1, 0), 8, 'element at (1,0) + 5 = 8' );
    is( $added->at(1, 1), 9, 'element at (1,1) + 5 = 9' );

    # Test with negative scalar
    my $added_neg = $m->add(-2);
    is( $added_neg->at(0, 0), -1, 'element at (0,0) + (-2) = -1' );
    is( $added_neg->at(0, 1), 0, 'element at (0,1) + (-2) = 0' );
    is( $added_neg->at(1, 0), 1, 'element at (1,0) + (-2) = 1' );
    is( $added_neg->at(1, 1), 2, 'element at (1,1) + (-2) = 2' );

    # Test with zero
    my $added_zero = $m->add(0);
    is( $added_zero->at(0, 0), 1, 'adding zero preserves original' );
    is( $added_zero->at(0, 1), 2, 'adding zero preserves original' );
    is( $added_zero->at(1, 0), 3, 'adding zero preserves original' );
    is( $added_zero->at(1, 1), 4, 'adding zero preserves original' );
});

subtest('add method - with another matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [5, 6, 7, 8] );

    my $added = $m1->add($m2);
    isa_ok( $added, 'Matrix', 'add returns a Matrix' );
    is( $added->rows, 2, 'result has correct number of rows' );
    is( $added->cols, 2, 'result has correct number of columns' );
    is( $added->at(0, 0), 6, 'element at (0,0): 1 + 5 = 6' );
    is( $added->at(0, 1), 8, 'element at (0,1): 2 + 6 = 8' );
    is( $added->at(1, 0), 10, 'element at (1,0): 3 + 7 = 10' );
    is( $added->at(1, 1), 12, 'element at (1,1): 4 + 8 = 12' );

    # Test with negative numbers
    my $m3 = Matrix->new( shape => [2, 2], data => [-1, -2, -3, -4] );
    my $added_neg = $m1->add($m3);
    is( $added_neg->at(0, 0), 0, 'element at (0,0): 1 + (-1) = 0' );
    is( $added_neg->at(0, 1), 0, 'element at (0,1): 2 + (-2) = 0' );
    is( $added_neg->at(1, 0), 0, 'element at (1,0): 3 + (-3) = 0' );
    is( $added_neg->at(1, 1), 0, 'element at (1,1): 4 + (-4) = 0' );
});

subtest('add method - with vector', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $v = Vector->initialize(2, [5, 6] );

    my $added = $m->add($v);
    isa_ok( $added, 'Matrix', 'add returns a Matrix' );
    is( $added->rows, 2, 'result has correct number of rows' );
    is( $added->cols, 2, 'result has correct number of columns' );
    is( $added->at(0, 0), 6, 'element at (0,0): 1 + 5 = 6' );
    is( $added->at(0, 1), 8, 'element at (0,1): 2 + 6 = 8' );
    is( $added->at(1, 0), 8, 'element at (1,0): 3 + 5 = 8' );
    is( $added->at(1, 1), 10, 'element at (1,1): 4 + 6 = 10' );
});

subtest('sub method - with scalar values', sub {
    my $m = Matrix->new( shape => [2, 2], data => [5, 10, 15, 20] );

    # Test subtraction with scalar
    my $subtracted = $m->sub(2);
    isa_ok( $subtracted, 'Matrix', 'sub returns a Matrix' );
    is( $subtracted->rows, 2, 'result has correct number of rows' );
    is( $subtracted->cols, 2, 'result has correct number of columns' );
    is( $subtracted->at(0, 0), 3, 'element at (0,0) - 2 = 3' );
    is( $subtracted->at(0, 1), 8, 'element at (0,1) - 2 = 8' );
    is( $subtracted->at(1, 0), 13, 'element at (1,0) - 2 = 13' );
    is( $subtracted->at(1, 1), 18, 'element at (1,1) - 2 = 18' );

    # Test with negative scalar (should add)
    my $subtracted_neg = $m->sub(-3);
    is( $subtracted_neg->at(0, 0), 8, 'element at (0,0) - (-3) = 8' );
    is( $subtracted_neg->at(0, 1), 13, 'element at (0,1) - (-3) = 13' );
    is( $subtracted_neg->at(1, 0), 18, 'element at (1,0) - (-3) = 18' );
    is( $subtracted_neg->at(1, 1), 23, 'element at (1,1) - (-3) = 23' );
});

subtest('sub method - with another matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [10, 20, 30, 40] );
    my $m2 = Matrix->new( shape => [2, 2], data => [3, 7, 12, 18] );

    my $subtracted = $m1->sub($m2);
    isa_ok( $subtracted, 'Matrix', 'sub returns a Matrix' );
    is( $subtracted->rows, 2, 'result has correct number of rows' );
    is( $subtracted->cols, 2, 'result has correct number of columns' );
    is( $subtracted->at(0, 0), 7, 'element at (0,0): 10 - 3 = 7' );
    is( $subtracted->at(0, 1), 13, 'element at (0,1): 20 - 7 = 13' );
    is( $subtracted->at(1, 0), 18, 'element at (1,0): 30 - 12 = 18' );
    is( $subtracted->at(1, 1), 22, 'element at (1,1): 40 - 18 = 22' );

    # Test with negative result
    my $m3 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m4 = Matrix->new( shape => [2, 2], data => [5, 10, 15, 20] );
    my $subtracted_neg = $m3->sub($m4);
    is( $subtracted_neg->at(0, 0), -4, 'element at (0,0): 1 - 5 = -4' );
    is( $subtracted_neg->at(0, 1), -8, 'element at (0,1): 2 - 10 = -8' );
    is( $subtracted_neg->at(1, 0), -12, 'element at (1,0): 3 - 15 = -12' );
    is( $subtracted_neg->at(1, 1), -16, 'element at (1,1): 4 - 20 = -16' );
});

subtest('sub method - with vector', sub {
    my $m = Matrix->new( shape => [2, 2], data => [10, 20, 30, 40] );
    my $v = Vector->initialize(2, [3, 7] );

    my $subtracted = $m->sub($v);
    isa_ok( $subtracted, 'Matrix', 'sub returns a Matrix' );
    is( $subtracted->rows, 2, 'result has correct number of rows' );
    is( $subtracted->cols, 2, 'result has correct number of columns' );
    is( $subtracted->at(0, 0), 7, 'element at (0,0): 10 - 3 = 7' );
    is( $subtracted->at(0, 1), 13, 'element at (0,1): 20 - 7 = 13' );
    is( $subtracted->at(1, 0), 27, 'element at (1,0): 30 - 3 = 27' );
    is( $subtracted->at(1, 1), 33, 'element at (1,1): 40 - 7 = 33' );
});

subtest('mul method - with scalar values', sub {
    my $m = Matrix->new( shape => [2, 2], data => [2, 3, 4, 5] );

    # Test multiplication with scalar
    my $multiplied = $m->mul(3);
    isa_ok( $multiplied, 'Matrix', 'mul returns a Matrix' );
    is( $multiplied->rows, 2, 'result has correct number of rows' );
    is( $multiplied->cols, 2, 'result has correct number of columns' );
    is( $multiplied->at(0, 0), 6, 'element at (0,0) * 3 = 6' );
    is( $multiplied->at(0, 1), 9, 'element at (0,1) * 3 = 9' );
    is( $multiplied->at(1, 0), 12, 'element at (1,0) * 3 = 12' );
    is( $multiplied->at(1, 1), 15, 'element at (1,1) * 3 = 15' );

    # Test with negative scalar
    my $multiplied_neg = $m->mul(-2);
    is( $multiplied_neg->at(0, 0), -4, 'element at (0,0) * (-2) = -4' );
    is( $multiplied_neg->at(0, 1), -6, 'element at (0,1) * (-2) = -6' );
    is( $multiplied_neg->at(1, 0), -8, 'element at (1,0) * (-2) = -8' );
    is( $multiplied_neg->at(1, 1), -10, 'element at (1,1) * (-2) = -10' );

    # Test with zero
    my $multiplied_zero = $m->mul(0);
    is( $multiplied_zero->at(0, 0), 0, 'multiplying by zero gives zero' );
    is( $multiplied_zero->at(0, 1), 0, 'multiplying by zero gives zero' );
    is( $multiplied_zero->at(1, 0), 0, 'multiplying by zero gives zero' );
    is( $multiplied_zero->at(1, 1), 0, 'multiplying by zero gives zero' );
});

subtest('mul method - with another matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [2, 3, 4, 5] );
    my $m2 = Matrix->new( shape => [2, 2], data => [6, 7, 8, 9] );

    my $multiplied = $m1->mul($m2);
    isa_ok( $multiplied, 'Matrix', 'mul returns a Matrix' );
    is( $multiplied->rows, 2, 'result has correct number of rows' );
    is( $multiplied->cols, 2, 'result has correct number of columns' );
    is( $multiplied->at(0, 0), 12, 'element at (0,0): 2 * 6 = 12' );
    is( $multiplied->at(0, 1), 21, 'element at (0,1): 3 * 7 = 21' );
    is( $multiplied->at(1, 0), 32, 'element at (1,0): 4 * 8 = 32' );
    is( $multiplied->at(1, 1), 45, 'element at (1,1): 5 * 9 = 45' );

    # Test with negative numbers
    my $m3 = Matrix->new( shape => [2, 2], data => [-1, 2, -3, 4] );
    my $m4 = Matrix->new( shape => [2, 2], data => [3, -4, 5, -6] );
    my $multiplied_neg = $m3->mul($m4);
    is( $multiplied_neg->at(0, 0), -3, 'element at (0,0): -1 * 3 = -3' );
    is( $multiplied_neg->at(0, 1), -8, 'element at (0,1): 2 * (-4) = -8' );
    is( $multiplied_neg->at(1, 0), -15, 'element at (1,0): -3 * 5 = -15' );
    is( $multiplied_neg->at(1, 1), -24, 'element at (1,1): 4 * (-6) = -24' );
});

subtest('mul method - with vector', sub {
    my $m = Matrix->new( shape => [2, 2], data => [2, 3, 4, 5] );
    my $v = Vector->initialize(2, [6, 7] );

    my $multiplied = $m->mul($v);
    isa_ok( $multiplied, 'Matrix', 'mul returns a Matrix' );
    is( $multiplied->rows, 2, 'result has correct number of rows' );
    is( $multiplied->cols, 2, 'result has correct number of columns' );
    is( $multiplied->at(0, 0), 12, 'element at (0,0): 2 * 6 = 12' );
    is( $multiplied->at(0, 1), 21, 'element at (0,1): 3 * 7 = 21' );
    is( $multiplied->at(1, 0), 24, 'element at (1,0): 4 * 6 = 24' );
    is( $multiplied->at(1, 1), 35, 'element at (1,1): 5 * 7 = 35' );
});

subtest('div method - with scalar values', sub {
    my $m = Matrix->new( shape => [2, 2], data => [6, 9, 12, 15] );

    # Test division with scalar
    my $divided = $m->div(3);
    isa_ok( $divided, 'Matrix', 'div returns a Matrix' );
    is( $divided->rows, 2, 'result has correct number of rows' );
    is( $divided->cols, 2, 'result has correct number of columns' );
    is( $divided->at(0, 0), 2, 'element at (0,0) / 3 = 2' );
    is( $divided->at(0, 1), 3, 'element at (0,1) / 3 = 3' );
    is( $divided->at(1, 0), 4, 'element at (1,0) / 3 = 4' );
    is( $divided->at(1, 1), 5, 'element at (1,1) / 3 = 5' );

    # Test with negative scalar
    my $divided_neg = $m->div(-2);
    is( $divided_neg->at(0, 0), -3, 'element at (0,0) / (-2) = -3' );
    is( $divided_neg->at(0, 1), -4.5, 'element at (0,1) / (-2) = -4.5' );
    is( $divided_neg->at(1, 0), -6, 'element at (1,0) / (-2) = -6' );
    is( $divided_neg->at(1, 1), -7.5, 'element at (1,1) / (-2) = -7.5' );
});

subtest('div method - with another matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [12, 15, 18, 21] );
    my $m2 = Matrix->new( shape => [2, 2], data => [3, 5, 6, 7] );

    my $divided = $m1->div($m2);
    isa_ok( $divided, 'Matrix', 'div returns a Matrix' );
    is( $divided->rows, 2, 'result has correct number of rows' );
    is( $divided->cols, 2, 'result has correct number of columns' );
    is( $divided->at(0, 0), 4, 'element at (0,0): 12 / 3 = 4' );
    is( $divided->at(0, 1), 3, 'element at (0,1): 15 / 5 = 3' );
    is( $divided->at(1, 0), 3, 'element at (1,0): 18 / 6 = 3' );
    is( $divided->at(1, 1), 3, 'element at (1,1): 21 / 7 = 3' );

    # Test with floating point result
    my $m3 = Matrix->new( shape => [2, 2], data => [7, 8, 9, 10] );
    my $m4 = Matrix->new( shape => [2, 2], data => [2, 3, 4, 5] );
    my $divided_float = $m3->div($m4);
    is( $divided_float->at(0, 0), 3.5, 'element at (0,0): 7 / 2 = 3.5' );
    is( $divided_float->at(0, 1), 2.66666666666667, 'element at (0,1): 8 / 3 ~~ 2.667' );
    is( $divided_float->at(1, 0), 2.25, 'element at (1,0): 9 / 4 = 2.25' );
    is( $divided_float->at(1, 1), 2, 'element at (1,1): 10 / 5 = 2' );
});

subtest('div method - with vector', sub {
    my $m = Matrix->new( shape => [2, 2], data => [12, 15, 18, 21] );
    my $v = Vector->initialize(2, [3, 5] );

    my $divided = $m->div($v);
    isa_ok( $divided, 'Matrix', 'div returns a Matrix' );
    is( $divided->rows, 2, 'result has correct number of rows' );
    is( $divided->cols, 2, 'result has correct number of columns' );
    is( $divided->at(0, 0), 4, 'element at (0,0): 12 / 3 = 4' );
    is( $divided->at(0, 1), 3, 'element at (0,1): 15 / 5 = 3' );
    is( $divided->at(1, 0), 6, 'element at (1,0): 18 / 3 = 6' );
    is( $divided->at(1, 1), 4.2, 'element at (1,1): 21 / 5 = 4.2' );
});

subtest('mod method - with scalar values', sub {
    my $m = Matrix->new( shape => [2, 2], data => [7, 10, 15, 20] );

    # Test modulo with scalar
    my $modded = $m->mod(3);
    isa_ok( $modded, 'Matrix', 'mod returns a Matrix' );
    is( $modded->rows, 2, 'result has correct number of rows' );
    is( $modded->cols, 2, 'result has correct number of columns' );
    is( $modded->at(0, 0), 1, 'element at (0,0) % 3 = 1' );
    is( $modded->at(0, 1), 1, 'element at (0,1) % 3 = 1' );
    is( $modded->at(1, 0), 0, 'element at (1,0) % 3 = 0' );
    is( $modded->at(1, 1), 2, 'element at (1,1) % 3 = 2' );

    # Test with different modulus
    my $modded2 = $m->mod(4);
    is( $modded2->at(0, 0), 3, 'element at (0,0) % 4 = 3' );
    is( $modded2->at(0, 1), 2, 'element at (0,1) % 4 = 2' );
    is( $modded2->at(1, 0), 3, 'element at (1,0) % 4 = 3' );
    is( $modded2->at(1, 1), 0, 'element at (1,1) % 4 = 0' );
});

subtest('mod method - with another matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [10, 15, 20, 25] );
    my $m2 = Matrix->new( shape => [2, 2], data => [3, 4, 6, 7] );

    my $modded = $m1->mod($m2);
    isa_ok( $modded, 'Matrix', 'mod returns a Matrix' );
    is( $modded->rows, 2, 'result has correct number of rows' );
    is( $modded->cols, 2, 'result has correct number of columns' );
    is( $modded->at(0, 0), 1, 'element at (0,0): 10 % 3 = 1' );
    is( $modded->at(0, 1), 3, 'element at (0,1): 15 % 4 = 3' );
    is( $modded->at(1, 0), 2, 'element at (1,0): 20 % 6 = 2' );
    is( $modded->at(1, 1), 4, 'element at (1,1): 25 % 7 = 4' );

    # Test with exact division (remainder 0)
    my $m3 = Matrix->new( shape => [2, 2], data => [12, 15, 18, 21] );
    my $m4 = Matrix->new( shape => [2, 2], data => [3, 5, 6, 7] );
    my $modded_zero = $m3->mod($m4);
    is( $modded_zero->at(0, 0), 0, 'element at (0,0): 12 % 3 = 0' );
    is( $modded_zero->at(0, 1), 0, 'element at (0,1): 15 % 5 = 0' );
    is( $modded_zero->at(1, 0), 0, 'element at (1,0): 18 % 6 = 0' );
    is( $modded_zero->at(1, 1), 0, 'element at (1,1): 21 % 7 = 0' );
});

subtest('mod method - with vector', sub {
    my $m = Matrix->new( shape => [2, 2], data => [10, 15, 20, 25] );
    my $v = Vector->initialize(2, [3, 4] );

    my $modded = $m->mod($v);
    isa_ok( $modded, 'Matrix', 'mod returns a Matrix' );
    is( $modded->rows, 2, 'result has correct number of rows' );
    is( $modded->cols, 2, 'result has correct number of columns' );
    is( $modded->at(0, 0), 1, 'element at (0,0): 10 % 3 = 1' );
    is( $modded->at(0, 1), 3, 'element at (0,1): 15 % 4 = 3' );
    is( $modded->at(1, 0), 2, 'element at (1,0): 20 % 3 = 2' );
    is( $modded->at(1, 1), 1, 'element at (1,1): 25 % 4 = 1' );
});

# left out: 'math operations - with floating point numbers', of an overloaded operator (overloading is cut)

subtest('math operations - edge cases', sub {
    # Test with zero matrix
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );

    my $added = $m->add($zeros);
    for my $i (0..1) {
        for my $j (0..1) {
            is( $added->at($i, $j), $m->at($i, $j), "adding zero matrix preserves original at ($i,$j)" );
        }
    }

    my $multiplied = $m->mul($zeros);
    for my $i (0..1) {
        for my $j (0..1) {
            is( $multiplied->at($i, $j), 0, "multiplying by zero matrix gives 0 at ($i,$j)" );
        }
    }

    # Test with single element matrix
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    my $negated = $single->neg;
    is( $negated->at(0, 0), -42, 'negating single element works' );

    my $doubled = $single->mul(2);
    is( $doubled->at(0, 0), 84, 'multiplying single element works' );

    # Test with larger matrices
    my $large = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );
    my $negated_large = $large->neg;

    for my $i (0..2) {
        for my $j (0..2) {
            is( $negated_large->at($i, $j), -$large->at($i, $j), "negating large matrix at ($i,$j)" );
        }
    }
});

subtest('abs method - absolute value operation', sub {
    my $m = Matrix->new( shape => [2, 2], data => [-1, 2, -3, 4] );
    my $abs_result = $m->abs;

    isa_ok( $abs_result, 'Matrix', 'abs returns a Matrix' );
    is( $abs_result->rows, 2, 'result has correct number of rows' );
    is( $abs_result->cols, 2, 'result has correct number of columns' );
    is( $abs_result->at(0, 0), 1, 'element at (0,0): abs(-1) is 1' );
    is( $abs_result->at(0, 1), 2, 'element at (0,1): abs(2) is 2' );
    is( $abs_result->at(1, 0), 3, 'element at (1,0): abs(-3) is 3' );
    is( $abs_result->at(1, 1), 4, 'element at (1,1): abs(4) is 4' );

    # Test with all negative numbers
    my $m2 = Matrix->new( shape => [2, 2], data => [-1, -2, -3, -4] );
    my $abs_result2 = $m2->abs;
    is( $abs_result2->at(0, 0), 1, 'all negative: abs(-1) is 1' );
    is( $abs_result2->at(0, 1), 2, 'all negative: abs(-2) is 2' );
    is( $abs_result2->at(1, 0), 3, 'all negative: abs(-3) is 3' );
    is( $abs_result2->at(1, 1), 4, 'all negative: abs(-4) is 4' );
});

subtest('abs method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [-1.5, 2.5, -3.5, 4.5] );
    my $abs_result = $m->abs;

    is( $abs_result->at(0, 0), 1.5, 'floating point: abs(-1.5) is 1.5' );
    is( $abs_result->at(0, 1), 2.5, 'floating point: abs(2.5) is 2.5' );
    is( $abs_result->at(1, 0), 3.5, 'floating point: abs(-3.5) is 3.5' );
    is( $abs_result->at(1, 1), 4.5, 'floating point: abs(4.5) is 4.5' );
});

subtest('trunc method - truncation operation', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.7, 2.3, 3.9, 4.1] );
    my $trunc_result = $m->trunc;

    isa_ok( $trunc_result, 'Matrix', 'trunc returns a Matrix' );
    is( $trunc_result->rows, 2, 'result has correct number of rows' );
    is( $trunc_result->cols, 2, 'result has correct number of columns' );
    is( $trunc_result->at(0, 0), 1, 'element at (0,0): trunc(1.7) is 1' );
    is( $trunc_result->at(0, 1), 2, 'element at (0,1): trunc(2.3) is 2' );
    is( $trunc_result->at(1, 0), 3, 'element at (1,0): trunc(3.9) is 3' );
    is( $trunc_result->at(1, 1), 4, 'element at (1,1): trunc(4.1) is 4' );

    # Test with negative numbers
    my $m2 = Matrix->new( shape => [2, 2], data => [-1.7, -2.3, -3.9, -4.1] );
    my $trunc_result2 = $m2->trunc;
    is( $trunc_result2->at(0, 0), -1, 'negative: trunc(-1.7) is -1' );
    is( $trunc_result2->at(0, 1), -2, 'negative: trunc(-2.3) is -2' );
    is( $trunc_result2->at(1, 0), -3, 'negative: trunc(-3.9) is -3' );
    is( $trunc_result2->at(1, 1), -4, 'negative: trunc(-4.1) is -4' );
});

subtest('trunc method - with integers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $trunc_result = $m->trunc;

    is( $trunc_result->at(0, 0), 1, 'integer: trunc(1) is 1' );
    is( $trunc_result->at(0, 1), 2, 'integer: trunc(2) is 2' );
    is( $trunc_result->at(1, 0), 3, 'integer: trunc(3) is 3' );
    is( $trunc_result->at(1, 1), 4, 'integer: trunc(4) is 4' );
});
}

say "# 200-matrix/260-concat-stack.t";
{
my $matrix = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

subtest('concat method - basic horizontal concatenation', sub {
    # Create two 2x2 matrices
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [5, 6, 7, 8] );

    # Concatenate horizontally: [[1,2],[3,4]] concat [[5,6],[7,8]]
    # Result should be [[1,2,5,6],[3,4,7,8]]
    my $result = Matrix->concat($m1, $m2);

    isa_ok( $result, 'Matrix', 'concat returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 4, 'result matrix has 4 columns' );
    is( $result->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $result->at(0, 1), 2, 'element at (0,1) is 2' );
    is( $result->at(0, 2), 5, 'element at (0,2) is 5' );
    is( $result->at(0, 3), 6, 'element at (0,3) is 6' );
    is( $result->at(1, 0), 3, 'element at (1,0) is 3' );
    is( $result->at(1, 1), 4, 'element at (1,1) is 4' );
    is( $result->at(1, 2), 7, 'element at (1,2) is 7' );
    is( $result->at(1, 3), 8, 'element at (1,3) is 8' );
});

subtest('concat method - with different matrix sizes', sub {
    # 2x3 matrix concat 2x2 matrix = 2x5 matrix
    my $m1 = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );
    my $m2 = Matrix->new( shape => [2, 2], data => [7, 8, 9, 10] );

    # [[1,2,3],[4,5,6]] concat [[7,8],[9,10]]
    # Result: [[1,2,3,7,8],[4,5,6,9,10]]
    my $result = Matrix->concat($m1, $m2);

    isa_ok( $result, 'Matrix', 'concat returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 5, 'result matrix has 5 columns' );
    is( $result->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $result->at(0, 1), 2, 'element at (0,1) is 2' );
    is( $result->at(0, 2), 3, 'element at (0,2) is 3' );
    is( $result->at(0, 3), 7, 'element at (0,3) is 7' );
    is( $result->at(0, 4), 8, 'element at (0,4) is 8' );
    is( $result->at(1, 0), 4, 'element at (1,0) is 4' );
    is( $result->at(1, 1), 5, 'element at (1,1) is 5' );
    is( $result->at(1, 2), 6, 'element at (1,2) is 6' );
    is( $result->at(1, 3), 9, 'element at (1,3) is 9' );
    is( $result->at(1, 4), 10, 'element at (1,4) is 10' );

    # 3x2 matrix concat 3x1 matrix = 3x3 matrix
    my $m3 = Matrix->new( shape => [3, 2], data => [1, 2, 3, 4, 5, 6] );
    my $m4 = Matrix->new( shape => [3, 1], data => [7, 8, 9] );

    my $result2 = Matrix->concat($m3, $m4);

    isa_ok( $result2, 'Matrix', 'concat returns a Matrix' );
    is( $result2->rows, 3, 'result matrix has 3 rows' );
    is( $result2->cols, 3, 'result matrix has 3 columns' );
    is( $result2->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $result2->at(0, 1), 2, 'element at (0,1) is 2' );
    is( $result2->at(0, 2), 7, 'element at (0,2) is 7' );
    is( $result2->at(1, 0), 3, 'element at (1,0) is 3' );
    is( $result2->at(1, 1), 4, 'element at (1,1) is 4' );
    is( $result2->at(1, 2), 8, 'element at (1,2) is 8' );
    is( $result2->at(2, 0), 5, 'element at (2,0) is 5' );
    is( $result2->at(2, 1), 6, 'element at (2,1) is 6' );
    is( $result2->at(2, 2), 9, 'element at (2,2) is 9' );
});

subtest('concat method - with single column matrices', sub {
    # 2x1 matrix concat 2x1 matrix = 2x2 matrix
    my $m1 = Matrix->new( shape => [2, 1], data => [1, 2] );
    my $m2 = Matrix->new( shape => [2, 1], data => [3, 4] );

    my $result = Matrix->concat($m1, $m2);

    isa_ok( $result, 'Matrix', 'concat returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 2, 'result matrix has 2 columns' );
    is( $result->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $result->at(0, 1), 3, 'element at (0,1) is 3' );
    is( $result->at(1, 0), 2, 'element at (1,0) is 2' );
    is( $result->at(1, 1), 4, 'element at (1,1) is 4' );
});

subtest('concat method - with floating point numbers', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );
    my $m2 = Matrix->new( shape => [2, 2], data => [5.5, 6.5, 7.5, 8.5] );

    my $result = Matrix->concat($m1, $m2);

    isa_ok( $result, 'Matrix', 'concat returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 4, 'result matrix has 4 columns' );
    is( $result->at(0, 0), 1.5, 'element at (0,0) is 1.5' );
    is( $result->at(0, 1), 2.5, 'element at (0,1) is 2.5' );
    is( $result->at(0, 2), 5.5, 'element at (0,2) is 5.5' );
    is( $result->at(0, 3), 6.5, 'element at (0,3) is 6.5' );
    is( $result->at(1, 0), 3.5, 'element at (1,0) is 3.5' );
    is( $result->at(1, 1), 4.5, 'element at (1,1) is 4.5' );
    is( $result->at(1, 2), 7.5, 'element at (1,2) is 7.5' );
    is( $result->at(1, 3), 8.5, 'element at (1,3) is 8.5' );
});

subtest('concat method - error conditions', sub {
    # Test with matrices having different number of rows
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [3, 2], data => [5, 6, 7, 8, 9, 10] );

    throws_ok(sub { Matrix->concat($m1, $m2) }, 'concat with different row counts should cause error');

    # Test with matrices having different number of rows (reverse order)
    throws_ok(sub { Matrix->concat($m2, $m1) }, 'concat with different row counts should cause error (reverse order)');
});

subtest('concat method - edge cases', sub {
    # Test with single element matrices
    my $m1 = Matrix->new( shape => [1, 1], data => [42] );
    my $m2 = Matrix->new( shape => [1, 1], data => [99] );

    my $result = Matrix->concat($m1, $m2);

    isa_ok( $result, 'Matrix', 'concat returns a Matrix' );
    is( $result->rows, 1, 'result matrix has 1 row' );
    is( $result->cols, 2, 'result matrix has 2 columns' );
    is( $result->at(0, 0), 42, 'element at (0,0) is 42' );
    is( $result->at(0, 1), 99, 'element at (0,1) is 99' );

    # Test with zero matrices
    my $zeros1 = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    my $zeros2 = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );

    my $result_zeros = Matrix->concat($zeros1, $zeros2);

    isa_ok( $result_zeros, 'Matrix', 'concat returns a Matrix' );
    is( $result_zeros->rows, 2, 'result matrix has 2 rows' );
    is( $result_zeros->cols, 4, 'result matrix has 4 columns' );

    for my $i (0..1) {
        for my $j (0..3) {
            is( $result_zeros->at($i, $j), 0, "element at ($i,$j) is 0" );
        }
    }
});

subtest('stack method - basic vertical stacking', sub {
    # Create two 2x2 matrices
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [5, 6, 7, 8] );

    # Stack vertically: [[1,2],[3,4]] stack [[5,6],[7,8]]
    # Result should be [[1,2],[3,4],[5,6],[7,8]]
    my $result = Matrix->stack($m1, $m2);

    isa_ok( $result, 'Matrix', 'stack returns a Matrix' );
    is( $result->rows, 4, 'result matrix has 4 rows' );
    is( $result->cols, 2, 'result matrix has 2 columns' );
    is( $result->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $result->at(0, 1), 2, 'element at (0,1) is 2' );
    is( $result->at(1, 0), 3, 'element at (1,0) is 3' );
    is( $result->at(1, 1), 4, 'element at (1,1) is 4' );
    is( $result->at(2, 0), 5, 'element at (2,0) is 5' );
    is( $result->at(2, 1), 6, 'element at (2,1) is 6' );
    is( $result->at(3, 0), 7, 'element at (3,0) is 7' );
    is( $result->at(3, 1), 8, 'element at (3,1) is 8' );
});

subtest('stack method - with different matrix sizes', sub {
    # 2x3 matrix stack 1x3 matrix = 3x3 matrix
    my $m1 = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );
    my $m2 = Matrix->new( shape => [1, 3], data => [7, 8, 9] );

    # [[1,2,3],[4,5,6]] stack [[7,8,9]]
    # Result: [[1,2,3],[4,5,6],[7,8,9]]
    my $result = Matrix->stack($m1, $m2);

    isa_ok( $result, 'Matrix', 'stack returns a Matrix' );
    is( $result->rows, 3, 'result matrix has 3 rows' );
    is( $result->cols, 3, 'result matrix has 3 columns' );
    is( $result->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $result->at(0, 1), 2, 'element at (0,1) is 2' );
    is( $result->at(0, 2), 3, 'element at (0,2) is 3' );
    is( $result->at(1, 0), 4, 'element at (1,0) is 4' );
    is( $result->at(1, 1), 5, 'element at (1,1) is 5' );
    is( $result->at(1, 2), 6, 'element at (1,2) is 6' );
    is( $result->at(2, 0), 7, 'element at (2,0) is 7' );
    is( $result->at(2, 1), 8, 'element at (2,1) is 8' );
    is( $result->at(2, 2), 9, 'element at (2,2) is 9' );

    # 1x2 matrix stack 2x2 matrix = 3x2 matrix
    my $m3 = Matrix->new( shape => [1, 2], data => [1, 2] );
    my $m4 = Matrix->new( shape => [2, 2], data => [3, 4, 5, 6] );

    my $result2 = Matrix->stack($m3, $m4);

    isa_ok( $result2, 'Matrix', 'stack returns a Matrix' );
    is( $result2->rows, 3, 'result matrix has 3 rows' );
    is( $result2->cols, 2, 'result matrix has 2 columns' );
    is( $result2->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $result2->at(0, 1), 2, 'element at (0,1) is 2' );
    is( $result2->at(1, 0), 3, 'element at (1,0) is 3' );
    is( $result2->at(1, 1), 4, 'element at (1,1) is 4' );
    is( $result2->at(2, 0), 5, 'element at (2,0) is 5' );
    is( $result2->at(2, 1), 6, 'element at (2,1) is 6' );
});

subtest('stack method - with single row matrices', sub {
    # 1x2 matrix stack 1x2 matrix = 2x2 matrix
    my $m1 = Matrix->new( shape => [1, 2], data => [1, 2] );
    my $m2 = Matrix->new( shape => [1, 2], data => [3, 4] );

    my $result = Matrix->stack($m1, $m2);

    isa_ok( $result, 'Matrix', 'stack returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 2, 'result matrix has 2 columns' );
    is( $result->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $result->at(0, 1), 2, 'element at (0,1) is 2' );
    is( $result->at(1, 0), 3, 'element at (1,0) is 3' );
    is( $result->at(1, 1), 4, 'element at (1,1) is 4' );
});

subtest('stack method - with floating point numbers', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );
    my $m2 = Matrix->new( shape => [2, 2], data => [5.5, 6.5, 7.5, 8.5] );

    my $result = Matrix->stack($m1, $m2);

    isa_ok( $result, 'Matrix', 'stack returns a Matrix' );
    is( $result->rows, 4, 'result matrix has 4 rows' );
    is( $result->cols, 2, 'result matrix has 2 columns' );
    is( $result->at(0, 0), 1.5, 'element at (0,0) is 1.5' );
    is( $result->at(0, 1), 2.5, 'element at (0,1) is 2.5' );
    is( $result->at(1, 0), 3.5, 'element at (1,0) is 3.5' );
    is( $result->at(1, 1), 4.5, 'element at (1,1) is 4.5' );
    is( $result->at(2, 0), 5.5, 'element at (2,0) is 5.5' );
    is( $result->at(2, 1), 6.5, 'element at (2,1) is 6.5' );
    is( $result->at(3, 0), 7.5, 'element at (3,0) is 7.5' );
    is( $result->at(3, 1), 8.5, 'element at (3,1) is 8.5' );
});

subtest('stack method - error conditions', sub {
    # Test with matrices having different number of columns
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 3], data => [5, 6, 7, 8, 9, 10] );

    throws_ok(sub { Matrix->stack($m1, $m2) }, 'stack with different column counts should cause error');

    # Test with matrices having different number of columns (reverse order)
    throws_ok(sub { Matrix->stack($m2, $m1) }, 'stack with different column counts should cause error (reverse order)');
});

subtest('stack method - edge cases', sub {
    # Test with single element matrices
    my $m1 = Matrix->new( shape => [1, 1], data => [42] );
    my $m2 = Matrix->new( shape => [1, 1], data => [99] );

    my $result = Matrix->stack($m1, $m2);

    isa_ok( $result, 'Matrix', 'stack returns a Matrix' );
    is( $result->rows, 2, 'result matrix has 2 rows' );
    is( $result->cols, 1, 'result matrix has 1 column' );
    is( $result->at(0, 0), 42, 'element at (0,0) is 42' );
    is( $result->at(1, 0), 99, 'element at (1,0) is 99' );

    # Test with zero matrices
    my $zeros1 = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    my $zeros2 = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );

    my $result_zeros = Matrix->stack($zeros1, $zeros2);

    isa_ok( $result_zeros, 'Matrix', 'stack returns a Matrix' );
    is( $result_zeros->rows, 4, 'result matrix has 4 rows' );
    is( $result_zeros->cols, 2, 'result matrix has 2 columns' );

    for my $i (0..3) {
        for my $j (0..1) {
            is( $result_zeros->at($i, $j), 0, "element at ($i,$j) is 0" );
        }
    }
});

subtest('concat and stack methods - with identity matrices', sub {
    my $eye2 = Matrix->eye(2);
    my $eye2_copy = Matrix->eye(2);

    # Test concat with identity matrices
    my $concat_result = Matrix->concat($eye2, $eye2_copy);

    isa_ok( $concat_result, 'Matrix', 'concat returns a Matrix' );
    is( $concat_result->rows, 2, 'result matrix has 2 rows' );
    is( $concat_result->cols, 4, 'result matrix has 4 columns' );
    is( $concat_result->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $concat_result->at(0, 1), 0, 'element at (0,1) is 0' );
    is( $concat_result->at(0, 2), 1, 'element at (0,2) is 1' );
    is( $concat_result->at(0, 3), 0, 'element at (0,3) is 0' );
    is( $concat_result->at(1, 0), 0, 'element at (1,0) is 0' );
    is( $concat_result->at(1, 1), 1, 'element at (1,1) is 1' );
    is( $concat_result->at(1, 2), 0, 'element at (1,2) is 0' );
    is( $concat_result->at(1, 3), 1, 'element at (1,3) is 1' );

    # Test stack with identity matrices
    my $stack_result = Matrix->stack($eye2, $eye2_copy);

    isa_ok( $stack_result, 'Matrix', 'stack returns a Matrix' );
    is( $stack_result->rows, 4, 'result matrix has 4 rows' );
    is( $stack_result->cols, 2, 'result matrix has 2 columns' );
    is( $stack_result->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $stack_result->at(0, 1), 0, 'element at (0,1) is 0' );
    is( $stack_result->at(1, 0), 0, 'element at (1,0) is 0' );
    is( $stack_result->at(1, 1), 1, 'element at (1,1) is 1' );
    is( $stack_result->at(2, 0), 1, 'element at (2,0) is 1' );
    is( $stack_result->at(2, 1), 0, 'element at (2,1) is 0' );
    is( $stack_result->at(3, 0), 0, 'element at (3,0) is 0' );
    is( $stack_result->at(3, 1), 1, 'element at (3,1) is 1' );
});
}

say "# 200-matrix/270-accessors.t";
{
subtest('height method - matrix height calculation', sub {
    my $m1 = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );
    is( $m1->height, 1, '2x3 matrix has height 1 (rows - 1)' );

    my $m2 = Matrix->new( shape => [3, 2], data => [1, 2, 3, 4, 5, 6] );
    is( $m2->height, 2, '3x2 matrix has height 2 (rows - 1)' );

    my $m3 = Matrix->new( shape => [1, 5], data => [1, 2, 3, 4, 5] );
    is( $m3->height, 0, '1x5 matrix has height 0 (rows - 1)' );

    my $m4 = Matrix->new( shape => [4, 4], data => [1..16] );
    is( $m4->height, 3, '4x4 matrix has height 3 (rows - 1)' );
});

subtest('width method - matrix width calculation', sub {
    my $m1 = Matrix->new( shape => [2, 3], data => [1, 2, 3, 4, 5, 6] );
    is( $m1->width, 2, '2x3 matrix has width 2 (cols - 1)' );

    my $m2 = Matrix->new( shape => [3, 2], data => [1, 2, 3, 4, 5, 6] );
    is( $m2->width, 1, '3x2 matrix has width 1 (cols - 1)' );

    my $m3 = Matrix->new( shape => [5, 1], data => [1, 2, 3, 4, 5] );
    is( $m3->width, 0, '5x1 matrix has width 0 (cols - 1)' );

    my $m4 = Matrix->new( shape => [4, 4], data => [1..16] );
    is( $m4->width, 3, '4x4 matrix has width 3 (cols - 1)' );
});

subtest('row_at method - row access', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Test first row [1, 2, 3]
    my @row0 = $m->row_at(0);
    is( scalar @row0, 3, 'row_at returns correct number of elements' );
    is( $row0[0], 1, 'first element of row 0' );
    is( $row0[1], 2, 'second element of row 0' );
    is( $row0[2], 3, 'third element of row 0' );

    # Test second row [4, 5, 6]
    my @row1 = $m->row_at(1);
    is( $row1[0], 4, 'first element of row 1' );
    is( $row1[1], 5, 'second element of row 1' );
    is( $row1[2], 6, 'third element of row 1' );

    # Test third row [7, 8, 9]
    my @row2 = $m->row_at(2);
    is( $row2[0], 7, 'first element of row 2' );
    is( $row2[1], 8, 'second element of row 2' );
    is( $row2[2], 9, 'third element of row 2' );
});

subtest('row_at method - with different matrix sizes', sub {
    # Test with 2x4 matrix
    my $m1 = Matrix->new( shape => [2, 4], data => [1, 2, 3, 4, 5, 6, 7, 8] );

    my @row0 = $m1->row_at(0);
    is( scalar @row0, 4, '2x4 matrix row has 4 elements' );
    is( $row0[0], 1, 'first element' );
    is( $row0[3], 4, 'last element' );

    my @row1 = $m1->row_at(1);
    is( $row1[0], 5, 'first element of second row' );
    is( $row1[3], 8, 'last element of second row' );

    # Test with 4x2 matrix
    my $m2 = Matrix->new( shape => [4, 2], data => [1, 2, 3, 4, 5, 6, 7, 8] );

    my @row0_2 = $m2->row_at(0);
    is( scalar @row0_2, 2, '4x2 matrix row has 2 elements' );
    is( $row0_2[0], 1, 'first element' );
    is( $row0_2[1], 2, 'second element' );
});

subtest('row_at method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );

    my @row0 = $m->row_at(0);
    is( $row0[0], 1.5, 'first element of row 0 with floating point' );
    is( $row0[1], 2.5, 'second element of row 0 with floating point' );

    my @row1 = $m->row_at(1);
    is( $row1[0], 3.5, 'first element of row 1 with floating point' );
    is( $row1[1], 4.5, 'second element of row 1 with floating point' );
});

subtest('col_at method - column access', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Test first column [1, 4, 7]
    my @col0 = $m->col_at(0);
    is( scalar @col0, 3, 'col_at returns correct number of elements' );
    is( $col0[0], 1, 'first element of column 0' );
    is( $col0[1], 4, 'second element of column 0' );
    is( $col0[2], 7, 'third element of column 0' );

    # Test second column [2, 5, 8]
    my @col1 = $m->col_at(1);
    is( $col1[0], 2, 'first element of column 1' );
    is( $col1[1], 5, 'second element of column 1' );
    is( $col1[2], 8, 'third element of column 1' );

    # Test third column [3, 6, 9]
    my @col2 = $m->col_at(2);
    is( $col2[0], 3, 'first element of column 2' );
    is( $col2[1], 6, 'second element of column 2' );
    is( $col2[2], 9, 'third element of column 2' );
});

subtest('col_at method - with different matrix sizes', sub {
    # Test with 2x4 matrix
    my $m1 = Matrix->new( shape => [2, 4], data => [1, 2, 3, 4, 5, 6, 7, 8] );

    my @col0 = $m1->col_at(0);
    is( scalar @col0, 2, '2x4 matrix column has 2 elements' );
    is( $col0[0], 1, 'first element' );
    is( $col0[1], 5, 'second element' );

    my @col3 = $m1->col_at(3);
    is( $col3[0], 4, 'first element of last column' );
    is( $col3[1], 8, 'second element of last column' );

    # Test with 4x2 matrix
    my $m2 = Matrix->new( shape => [4, 2], data => [1, 2, 3, 4, 5, 6, 7, 8] );

    my @col0_2 = $m2->col_at(0);
    is( scalar @col0_2, 4, '4x2 matrix column has 4 elements' );
    is( $col0_2[0], 1, 'first element' );
    is( $col0_2[3], 7, 'last element' );
});

subtest('col_at method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );

    my @col0 = $m->col_at(0);
    is( $col0[0], 1.5, 'first element of column 0 with floating point' );
    is( $col0[1], 3.5, 'second element of column 0 with floating point' );

    my @col1 = $m->col_at(1);
    is( $col1[0], 2.5, 'first element of column 1 with floating point' );
    is( $col1[1], 4.5, 'second element of column 1 with floating point' );
});

subtest('accessor methods - edge cases', sub {
    # Test with single element matrix
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    is( $single->height, 0, 'single element matrix has height 0' );
    is( $single->width, 0, 'single element matrix has width 0' );

    my @row = $single->row_at(0);
    is( scalar @row, 1, 'single element matrix row has 1 element' );
    is( $row[0], 42, 'single element matrix row element is correct' );

    my @col = $single->col_at(0);
    is( scalar @col, 1, 'single element matrix column has 1 element' );
    is( $col[0], 42, 'single element matrix column element is correct' );

    # Test with zero matrix
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    is( $zeros->height, 1, 'zero matrix has correct height' );
    is( $zeros->width, 1, 'zero matrix has correct width' );

    my @zero_row = $zeros->row_at(0);
    is( $zero_row[0], 0, 'zero matrix row element is 0' );
    is( $zero_row[1], 0, 'zero matrix row element is 0' );

    my @zero_col = $zeros->col_at(0);
    is( $zero_col[0], 0, 'zero matrix column element is 0' );
    is( $zero_col[1], 0, 'zero matrix column element is 0' );
});

subtest('accessor methods - error conditions', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test accessing out of bounds rows
    throws_ok(sub { $m->row_at(2) }, 'row_at(2) on 2x2 matrix should cause error');
    throws_ok(sub { $m->row_at(-1) }, 'row_at(-1) should cause error');

    # Test accessing out of bounds columns
    throws_ok(sub { $m->col_at(2) }, 'col_at(2) on 2x2 matrix should cause error');
    throws_ok(sub { $m->col_at(-1) }, 'col_at(-1) should cause error');
});
}

say "# 200-matrix/280-reductions.t";
{
subtest('sum method - basic summation', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $sum = $m->sum;

    is( $sum, 10, 'sum of [1,2,3,4] is 10' );

    # Test with different values
    my $m2 = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );
    my $sum2 = $m2->sum;
    is( $sum2, 45, 'sum of [1..9] is 45' );

    # Test with negative numbers
    my $m3 = Matrix->new( shape => [2, 2], data => [-1, -2, -3, -4] );
    my $sum3 = $m3->sum;
    is( $sum3, -10, 'sum of negative numbers is correct' );

    # Test with mixed signs
    my $m4 = Matrix->new( shape => [2, 2], data => [1, -2, 3, -4] );
    my $sum4 = $m4->sum;
    is( $sum4, -2, 'sum of mixed signs is correct' );
});

subtest('sum method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );
    my $sum = $m->sum;

    is( $sum, 12.0, 'sum of floating point numbers is correct' );

    # Test with more precision
    my $m2 = Matrix->new( shape => [2, 2], data => [0.1, 0.2, 0.3, 0.4] );
    my $sum2 = $m2->sum;
    is( $sum2, 1.0, 'sum of small floating point numbers is correct' );
});

subtest('sum method - edge cases', sub {
    # Test with zero matrix
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    my $sum_zeros = $zeros->sum;
    is( $sum_zeros, 0, 'sum of zero matrix is 0' );

    # Test with single element
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    my $sum_single = $single->sum;
    is( $sum_single, 42, 'sum of single element is the element itself' );

    # Test with larger matrix
    my @data = (1..100);  # 10x10 matrix
    my $large = Matrix->new( shape => [10, 10], data => \@data );
    my $sum_large = $large->sum;
    is( $sum_large, 5050, 'sum of 1..100 is 5050' );
});

subtest('min_value method - finding minimum value', sub {
    my $m = Matrix->new( shape => [2, 2], data => [5, 2, 8, 1] );
    my $min = $m->min_value;

    is( $min, 1, 'min_value of [5,2,8,1] is 1' );

    # Test with different values
    my $m2 = Matrix->new( shape => [3, 3], data => [9, 8, 7, 6, 5, 4, 3, 2, 1] );
    my $min2 = $m2->min_value;
    is( $min2, 1, 'min_value of [9..1] is 1' );

    # Test with negative numbers
    my $m3 = Matrix->new( shape => [2, 2], data => [-1, -5, -3, -2] );
    my $min3 = $m3->min_value;
    is( $min3, -5, 'min_value of negative numbers is correct' );

    # Test with mixed signs
    my $m4 = Matrix->new( shape => [2, 2], data => [1, -2, 3, -4] );
    my $min4 = $m4->min_value;
    is( $min4, -4, 'min_value of mixed signs is correct' );
});

subtest('min_value method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 0.5, 3.5] );
    my $min = $m->min_value;

    is( $min, 0.5, 'min_value of floating point numbers is correct' );

    # Test with negative floating point
    my $m2 = Matrix->new( shape => [2, 2], data => [-1.5, -2.5, -0.5, -3.5] );
    my $min2 = $m2->min_value;
    is( $min2, -3.5, 'min_value of negative floating point numbers is correct' );
});

subtest('min_value method - edge cases', sub {
    # Test with all same values
    my $same = Matrix->new( shape => [2, 2], data => [5, 5, 5, 5] );
    my $min_same = $same->min_value;
    is( $min_same, 5, 'min_value of all same values is that value' );

    # Test with single element
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    my $min_single = $single->min_value;
    is( $min_single, 42, 'min_value of single element is the element itself' );

    # Test with zero matrix
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    my $min_zeros = $zeros->min_value;
    is( $min_zeros, 0, 'min_value of zero matrix is 0' );
});

subtest('max_value method - finding maximum value', sub {
    my $m = Matrix->new( shape => [2, 2], data => [5, 2, 8, 1] );
    my $max = $m->max_value;

    is( $max, 8, 'max_value of [5,2,8,1] is 8' );

    # Test with different values
    my $m2 = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );
    my $max2 = $m2->max_value;
    is( $max2, 9, 'max_value of [1..9] is 9' );

    # Test with negative numbers
    my $m3 = Matrix->new( shape => [2, 2], data => [-1, -5, -3, -2] );
    my $max3 = $m3->max_value;
    is( $max3, -1, 'max_value of negative numbers is correct' );

    # Test with mixed signs
    my $m4 = Matrix->new( shape => [2, 2], data => [1, -2, 3, -4] );
    my $max4 = $m4->max_value;
    is( $max4, 3, 'max_value of mixed signs is correct' );
});

subtest('max_value method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 0.5, 3.5] );
    my $max = $m->max_value;

    is( $max, 3.5, 'max_value of floating point numbers is correct' );

    # Test with negative floating point
    my $m2 = Matrix->new( shape => [2, 2], data => [-1.5, -2.5, -0.5, -3.5] );
    my $max2 = $m2->max_value;
    is( $max2, -0.5, 'max_value of negative floating point numbers is correct' );
});

subtest('max_value method - edge cases', sub {
    # Test with all same values
    my $same = Matrix->new( shape => [2, 2], data => [5, 5, 5, 5] );
    my $max_same = $same->max_value;
    is( $max_same, 5, 'max_value of all same values is that value' );

    # Test with single element
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    my $max_single = $single->max_value;
    is( $max_single, 42, 'max_value of single element is the element itself' );

    # Test with zero matrix
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    my $max_zeros = $zeros->max_value;
    is( $max_zeros, 0, 'max_value of zero matrix is 0' );
});
}

say "# 200-matrix/290-comparisons.t";
{
subtest('eq method - equality comparison with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test equality with scalar
    my $eq_result = $m->eq(2);
    isa_ok( $eq_result, 'Matrix', 'eq returns a Matrix' );
    is( $eq_result->rows, 2, 'result has correct rows' );
    is( $eq_result->cols, 2, 'result has correct columns' );
    is( $eq_result->at(0, 0), 0, 'element at (0,0): 1 == 2 is false (empty string)' );
    is( $eq_result->at(0, 1), 1, 'element at (0,1): 2 == 2 is true (1)' );
    is( $eq_result->at(1, 0), 0, 'element at (1,0): 3 == 2 is false (empty string)' );
    is( $eq_result->at(1, 1), 0, 'element at (1,1): 4 == 2 is false (empty string)' );

    # Test with different scalar
    my $eq_result2 = $m->eq(3);
    is( $eq_result2->at(1, 0), 1, 'element at (1,0): 3 == 3 is true (1)' );
    is( $eq_result2->at(0, 0), 0, 'element at (0,0): 1 == 3 is false (empty string)' );
});

subtest('eq method - equality comparison with matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m3 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 5] );

    # Test equality with identical matrix
    my $eq_result = $m1->eq($m2);
    isa_ok( $eq_result, 'Matrix', 'eq returns a Matrix' );
    is( $eq_result->at(0, 0), 1, 'identical matrices: element at (0,0) is equal' );
    is( $eq_result->at(0, 1), 1, 'identical matrices: element at (0,1) is equal' );
    is( $eq_result->at(1, 0), 1, 'identical matrices: element at (1,0) is equal' );
    is( $eq_result->at(1, 1), 1, 'identical matrices: element at (1,1) is equal' );

    # Test equality with different matrix
    my $eq_result2 = $m1->eq($m3);
    is( $eq_result2->at(0, 0), 1, 'different matrices: element at (0,0) is equal' );
    is( $eq_result2->at(0, 1), 1, 'different matrices: element at (0,1) is equal' );
    is( $eq_result2->at(1, 0), 1, 'different matrices: element at (1,0) is equal' );
    is( $eq_result2->at(1, 1), 0, 'different matrices: element at (1,1) is not equal' );
});

subtest('ne method - inequality comparison with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test inequality with scalar
    my $ne_result = $m->ne(2);
    isa_ok( $ne_result, 'Matrix', 'ne returns a Matrix' );
    is( $ne_result->at(0, 0), 1, 'element at (0,0): 1 != 2 is true (1)' );
    is( $ne_result->at(0, 1), 0, 'element at (0,1): 2 != 2 is false (empty string)' );
    is( $ne_result->at(1, 0), 1, 'element at (1,0): 3 != 2 is true (1)' );
    is( $ne_result->at(1, 1), 1, 'element at (1,1): 4 != 2 is true (1)' );
});

subtest('ne method - inequality comparison with matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m3 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 5] );

    # Test inequality with identical matrix
    my $ne_result = $m1->ne($m2);
    is( $ne_result->at(0, 0), 0, 'identical matrices: element at (0,0) is not unequal' );
    is( $ne_result->at(0, 1), 0, 'identical matrices: element at (0,1) is not unequal' );
    is( $ne_result->at(1, 0), 0, 'identical matrices: element at (1,0) is not unequal' );
    is( $ne_result->at(1, 1), 0, 'identical matrices: element at (1,1) is not unequal' );

    # Test inequality with different matrix
    my $ne_result2 = $m1->ne($m3);
    is( $ne_result2->at(0, 0), 0, 'different matrices: element at (0,0) is not unequal' );
    is( $ne_result2->at(0, 1), 0, 'different matrices: element at (0,1) is not unequal' );
    is( $ne_result2->at(1, 0), 0, 'different matrices: element at (1,0) is not unequal' );
    is( $ne_result2->at(1, 1), 1, 'different matrices: element at (1,1) is unequal' );
});

subtest('lt method - less than comparison with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test less than with scalar
    my $lt_result = $m->lt(3);
    isa_ok( $lt_result, 'Matrix', 'lt returns a Matrix' );
    is( $lt_result->at(0, 0), 1, 'element at (0,0): 1 < 3 is true (1)' );
    is( $lt_result->at(0, 1), 1, 'element at (0,1): 2 < 3 is true (1)' );
    is( $lt_result->at(1, 0), 0, 'element at (1,0): 3 < 3 is false (empty string)' );
    is( $lt_result->at(1, 1), 0, 'element at (1,1): 4 < 3 is false (empty string)' );
});

subtest('lt method - less than comparison with matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [2, 3, 4, 5] );

    # Test less than with matrix
    my $lt_result = $m1->lt($m2);
    isa_ok( $lt_result, 'Matrix', 'lt returns a Matrix' );
    is( $lt_result->at(0, 0), 1, 'element at (0,0): 1 < 2 is true (1)' );
    is( $lt_result->at(0, 1), 1, 'element at (0,1): 2 < 3 is true (1)' );
    is( $lt_result->at(1, 0), 1, 'element at (1,0): 3 < 4 is true (1)' );
    is( $lt_result->at(1, 1), 1, 'element at (1,1): 4 < 5 is true (1)' );
});

subtest('le method - less than or equal comparison with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test less than or equal with scalar
    my $le_result = $m->le(3);
    isa_ok( $le_result, 'Matrix', 'le returns a Matrix' );
    is( $le_result->at(0, 0), 1, 'element at (0,0): 1 <= 3 is true (1)' );
    is( $le_result->at(0, 1), 1, 'element at (0,1): 2 <= 3 is true (1)' );
    is( $le_result->at(1, 0), 1, 'element at (1,0): 3 <= 3 is true (1)' );
    is( $le_result->at(1, 1), 0, 'element at (1,1): 4 <= 3 is false (empty string)' );
});

subtest('gt method - greater than comparison with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test greater than with scalar
    my $gt_result = $m->gt(2);
    isa_ok( $gt_result, 'Matrix', 'gt returns a Matrix' );
    is( $gt_result->at(0, 0), 0, 'element at (0,0): 1 > 2 is false (empty string)' );
    is( $gt_result->at(0, 1), 0, 'element at (0,1): 2 > 2 is false (empty string)' );
    is( $gt_result->at(1, 0), 1, 'element at (1,0): 3 > 2 is true (1)' );
    is( $gt_result->at(1, 1), 1, 'element at (1,1): 4 > 2 is true (1)' );
});

subtest('ge method - greater than or equal comparison with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test greater than or equal with scalar
    my $ge_result = $m->ge(2);
    isa_ok( $ge_result, 'Matrix', 'ge returns a Matrix' );
    is( $ge_result->at(0, 0), 0, 'element at (0,0): 1 >= 2 is false (empty string)' );
    is( $ge_result->at(0, 1), 1, 'element at (0,1): 2 >= 2 is true (1)' );
    is( $ge_result->at(1, 0), 1, 'element at (1,0): 3 >= 2 is true (1)' );
    is( $ge_result->at(1, 1), 1, 'element at (1,1): 4 >= 2 is true (1)' );
});

subtest('cmp method - comparison with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test comparison with scalar
    my $cmp_result = $m->cmp(2);
    isa_ok( $cmp_result, 'Matrix', 'cmp returns a Matrix' );
    is( $cmp_result->at(0, 0), -1, 'element at (0,0): 1 <=> 2 is -1' );
    is( $cmp_result->at(0, 1), 0, 'element at (0,1): 2 <=> 2 is 0' );
    is( $cmp_result->at(1, 0), 1, 'element at (1,0): 3 <=> 2 is 1' );
    is( $cmp_result->at(1, 1), 1, 'element at (1,1): 4 <=> 2 is 1' );
});

subtest('cmp method - comparison with matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [2, 2, 2, 5] );

    # Test comparison with matrix
    my $cmp_result = $m1->cmp($m2);
    isa_ok( $cmp_result, 'Matrix', 'cmp returns a Matrix' );
    is( $cmp_result->at(0, 0), -1, 'element at (0,0): 1 <=> 2 is -1' );
    is( $cmp_result->at(0, 1), 0, 'element at (0,1): 2 <=> 2 is 0' );
    is( $cmp_result->at(1, 0), 1, 'element at (1,0): 3 <=> 2 is 1' );
    is( $cmp_result->at(1, 1), -1, 'element at (1,1): 4 <=> 5 is -1' );
});

subtest('comparison methods - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );

    # Test equality with floating point
    my $eq_result = $m->eq(2.5);
    is( $eq_result->at(0, 0), 0, 'floating point equality: 1.5 == 2.5 is false' );
    is( $eq_result->at(0, 1), 1, 'floating point equality: 2.5 == 2.5 is true' );

    # Test less than with floating point
    my $lt_result = $m->lt(3.0);
    is( $lt_result->at(0, 0), 1, 'floating point less than: 1.5 < 3.0 is true' );
    is( $lt_result->at(1, 0), 0, 'floating point less than: 3.5 < 3.0 is false' );

    # Test greater than with floating point
    my $gt_result = $m->gt(2.0);
    is( $gt_result->at(0, 0), 0, 'floating point greater than: 1.5 > 2.0 is false' );
    is( $gt_result->at(0, 1), 1, 'floating point greater than: 2.5 > 2.0 is true' );
});

subtest('comparison methods - with negative numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [-1, -2, -3, -4] );

    # Test less than with negative numbers
    my $lt_result = $m->lt(-2);
    is( $lt_result->at(0, 0), 0, 'negative less than: -1 < -2 is false' );
    is( $lt_result->at(0, 1), 0, 'negative less than: -2 < -2 is false' );
    is( $lt_result->at(1, 0), 1, 'negative less than: -3 < -2 is true' );
    is( $lt_result->at(1, 1), 1, 'negative less than: -4 < -2 is true' );

    # Test greater than with negative numbers
    my $gt_result = $m->gt(-3);
    is( $gt_result->at(0, 0), 1, 'negative greater than: -1 > -3 is true' );
    is( $gt_result->at(0, 1), 1, 'negative greater than: -2 > -3 is true' );
    is( $gt_result->at(1, 0), 0, 'negative greater than: -3 > -3 is false' );
    is( $gt_result->at(1, 1), 0, 'negative greater than: -4 > -3 is false' );
});

subtest('comparison methods - edge cases', sub {
    # Test with zero matrix
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    my $eq_zero = $zeros->eq(0);
    is( $eq_zero->at(0, 0), 1, 'zero matrix equality with 0 is true' );
    is( $eq_zero->at(1, 1), 1, 'zero matrix equality with 0 is true' );

    # Test with single element
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    my $eq_single = $single->eq(42);
    is( $eq_single->at(0, 0), 1, 'single element equality is true' );

    my $lt_single = $single->lt(50);
    is( $lt_single->at(0, 0), 1, 'single element less than is true' );

    # Test with larger matrix
    my $large = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );
    my $gt_large = $large->gt(5);
    is( $gt_large->at(1, 1), 0, 'large matrix: 5 > 5 is false' );
    is( $gt_large->at(2, 2), 1, 'large matrix: 9 > 5 is true' );
});
}

say "# 200-matrix/300-logical-math.t";
{
subtest('not method - logical not operation', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 0, 2, 0] );
    my $not_result = $m->not;

    isa_ok( $not_result, 'Matrix', 'not returns a Matrix' );
    is( $not_result->rows, 2, 'result has correct rows' );
    is( $not_result->cols, 2, 'result has correct columns' );
    is( $not_result->at(0, 0), 0, 'element at (0,0): !1 is 0' );
    is( $not_result->at(0, 1), 1, 'element at (0,1): !0 is 1' );
    is( $not_result->at(1, 0), 0, 'element at (1,0): !2 is 0' );
    is( $not_result->at(1, 1), 1, 'element at (1,1): !0 is 1' );

    # Test with different values
    my $m2 = Matrix->new( shape => [2, 2], data => [0, 1, 0, 1] );
    my $not_result2 = $m2->not;
    is( $not_result2->at(0, 0), 1, 'element at (0,0): !0 is 1' );
    is( $not_result2->at(0, 1), 0, 'element at (0,1): !1 is 0' );
    is( $not_result2->at(1, 0), 1, 'element at (1,0): !0 is 1' );
    is( $not_result2->at(1, 1), 0, 'element at (1,1): !1 is 0' );
});

subtest('not method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [0.0, 1.5, 0.0, 2.5] );
    my $not_result = $m->not;

    is( $not_result->at(0, 0), 1, 'floating point: !0.0 is 1' );
    is( $not_result->at(0, 1), 0, 'floating point: !1.5 is 0' );
    is( $not_result->at(1, 0), 1, 'floating point: !0.0 is 1' );
    is( $not_result->at(1, 1), 0, 'floating point: !2.5 is 0' );
});

subtest('not method - with negative numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [0, -1, 0, -2] );
    my $not_result = $m->not;

    is( $not_result->at(0, 0), 1, 'negative: !0 is 1' );
    is( $not_result->at(0, 1), 0, 'negative: !(-1) is 0' );
    is( $not_result->at(1, 0), 1, 'negative: !0 is 1' );
    is( $not_result->at(1, 1), 0, 'negative: !(-2) is 0' );
});

subtest('min method - minimum with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [5, 2, 8, 1] );
    my $min_result = $m->min(3);

    isa_ok( $min_result, 'Matrix', 'min returns a Matrix' );
    is( $min_result->rows, 2, 'result has correct rows' );
    is( $min_result->cols, 2, 'result has correct columns' );
    is( $min_result->at(0, 0), 3, 'element at (0,0): min(5, 3) is 3' );
    is( $min_result->at(0, 1), 2, 'element at (0,1): min(2, 3) is 2' );
    is( $min_result->at(1, 0), 3, 'element at (1,0): min(8, 3) is 3' );
    is( $min_result->at(1, 1), 1, 'element at (1,1): min(1, 3) is 1' );
});

subtest('min method - minimum with matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [5, 2, 8, 1] );
    my $m2 = Matrix->new( shape => [2, 2], data => [3, 4, 2, 6] );
    my $min_result = $m1->min($m2);

    isa_ok( $min_result, 'Matrix', 'min returns a Matrix' );
    is( $min_result->at(0, 0), 3, 'element at (0,0): min(5, 3) is 3' );
    is( $min_result->at(0, 1), 2, 'element at (0,1): min(2, 4) is 2' );
    is( $min_result->at(1, 0), 2, 'element at (1,0): min(8, 2) is 2' );
    is( $min_result->at(1, 1), 1, 'element at (1,1): min(1, 6) is 1' );
});

subtest('max method - maximum with scalar', sub {
    my $m = Matrix->new( shape => [2, 2], data => [5, 2, 8, 1] );
    my $max_result = $m->max(3);

    isa_ok( $max_result, 'Matrix', 'max returns a Matrix' );
    is( $max_result->rows, 2, 'result has correct rows' );
    is( $max_result->cols, 2, 'result has correct columns' );
    is( $max_result->at(0, 0), 5, 'element at (0,0): max(5, 3) is 5' );
    is( $max_result->at(0, 1), 3, 'element at (0,1): max(2, 3) is 3' );
    is( $max_result->at(1, 0), 8, 'element at (1,0): max(8, 3) is 8' );
    is( $max_result->at(1, 1), 3, 'element at (1,1): max(1, 3) is 3' );
});

subtest('max method - maximum with matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [5, 2, 8, 1] );
    my $m2 = Matrix->new( shape => [2, 2], data => [3, 4, 2, 6] );
    my $max_result = $m1->max($m2);

    isa_ok( $max_result, 'Matrix', 'max returns a Matrix' );
    is( $max_result->at(0, 0), 5, 'element at (0,0): max(5, 3) is 5' );
    is( $max_result->at(0, 1), 4, 'element at (0,1): max(2, 4) is 4' );
    is( $max_result->at(1, 0), 8, 'element at (1,0): max(8, 2) is 8' );
    is( $max_result->at(1, 1), 6, 'element at (1,1): max(1, 6) is 6' );
});

subtest('trunc method - truncation operation', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.7, 2.3, 3.9, 4.1] );
    my $trunc_result = $m->trunc;

    isa_ok( $trunc_result, 'Matrix', 'trunc returns a Matrix' );
    is( $trunc_result->rows, 2, 'result has correct rows' );
    is( $trunc_result->cols, 2, 'result has correct columns' );
    is( $trunc_result->at(0, 0), 1, 'element at (0,0): trunc(1.7) is 1' );
    is( $trunc_result->at(0, 1), 2, 'element at (0,1): trunc(2.3) is 2' );
    is( $trunc_result->at(1, 0), 3, 'element at (1,0): trunc(3.9) is 3' );
    is( $trunc_result->at(1, 1), 4, 'element at (1,1): trunc(4.1) is 4' );

    # Test with negative numbers
    my $m2 = Matrix->new( shape => [2, 2], data => [-1.7, -2.3, -3.9, -4.1] );
    my $trunc_result2 = $m2->trunc;
    is( $trunc_result2->at(0, 0), -1, 'negative: trunc(-1.7) is -1' );
    is( $trunc_result2->at(0, 1), -2, 'negative: trunc(-2.3) is -2' );
    is( $trunc_result2->at(1, 0), -3, 'negative: trunc(-3.9) is -3' );
    is( $trunc_result2->at(1, 1), -4, 'negative: trunc(-4.1) is -4' );
});

subtest('trunc method - with integers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $trunc_result = $m->trunc;

    is( $trunc_result->at(0, 0), 1, 'integer: trunc(1) is 1' );
    is( $trunc_result->at(0, 1), 2, 'integer: trunc(2) is 2' );
    is( $trunc_result->at(1, 0), 3, 'integer: trunc(3) is 3' );
    is( $trunc_result->at(1, 1), 4, 'integer: trunc(4) is 4' );
});

subtest('abs method - absolute value operation', sub {
    my $m = Matrix->new( shape => [2, 2], data => [-1, 2, -3, 4] );
    my $abs_result = $m->abs;

    isa_ok( $abs_result, 'Matrix', 'abs returns a Matrix' );
    is( $abs_result->rows, 2, 'result has correct rows' );
    is( $abs_result->cols, 2, 'result has correct columns' );
    is( $abs_result->at(0, 0), 1, 'element at (0,0): abs(-1) is 1' );
    is( $abs_result->at(0, 1), 2, 'element at (0,1): abs(2) is 2' );
    is( $abs_result->at(1, 0), 3, 'element at (1,0): abs(-3) is 3' );
    is( $abs_result->at(1, 1), 4, 'element at (1,1): abs(4) is 4' );

    # Test with all negative numbers
    my $m2 = Matrix->new( shape => [2, 2], data => [-1, -2, -3, -4] );
    my $abs_result2 = $m2->abs;
    is( $abs_result2->at(0, 0), 1, 'all negative: abs(-1) is 1' );
    is( $abs_result2->at(0, 1), 2, 'all negative: abs(-2) is 2' );
    is( $abs_result2->at(1, 0), 3, 'all negative: abs(-3) is 3' );
    is( $abs_result2->at(1, 1), 4, 'all negative: abs(-4) is 4' );
});

subtest('abs method - with floating point numbers', sub {
    my $m = Matrix->new( shape => [2, 2], data => [-1.5, 2.5, -3.5, 4.5] );
    my $abs_result = $m->abs;

    is( $abs_result->at(0, 0), 1.5, 'floating point: abs(-1.5) is 1.5' );
    is( $abs_result->at(0, 1), 2.5, 'floating point: abs(2.5) is 2.5' );
    is( $abs_result->at(1, 0), 3.5, 'floating point: abs(-3.5) is 3.5' );
    is( $abs_result->at(1, 1), 4.5, 'floating point: abs(4.5) is 4.5' );
});

subtest('logical and math methods - edge cases', sub {
    # Test with zero matrix
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    my $not_zeros = $zeros->not;
    is( $not_zeros->at(0, 0), 1, 'zero matrix: !0 is 1' );
    is( $not_zeros->at(1, 1), 1, 'zero matrix: !0 is 1' );

    my $abs_zeros = $zeros->abs;
    is( $abs_zeros->at(0, 0), 0, 'zero matrix: abs(0) is 0' );

    my $trunc_zeros = $zeros->trunc;
    is( $trunc_zeros->at(0, 0), 0, 'zero matrix: trunc(0) is 0' );

    # Test with single element
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    my $not_single = $single->not;
    is( $not_single->at(0, 0), 0, 'single element: !42 is 0' );

    my $abs_single = $single->abs;
    is( $abs_single->at(0, 0), 42, 'single element: abs(42) is 42' );

    my $trunc_single = $single->trunc;
    is( $trunc_single->at(0, 0), 42, 'single element: trunc(42) is 42' );

    # Test min/max with single element
    my $min_single = $single->min(50);
    is( $min_single->at(0, 0), 42, 'single element: min(42, 50) is 42' );

    my $max_single = $single->max(30);
    is( $max_single->at(0, 0), 42, 'single element: max(42, 30) is 42' );
});

subtest('logical and math methods - with larger matrices', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 0, 2, 0, 3, 0, 4, 0, 5] );

    # Test not with larger matrix
    my $not_result = $m->not;
    is( $not_result->at(0, 0), 0, 'larger matrix: !1 is 0' );
    is( $not_result->at(0, 1), 1, 'larger matrix: !0 is 1' );
    is( $not_result->at(1, 1), 0, 'larger matrix: !3 is 0' );
    is( $not_result->at(2, 2), 0, 'larger matrix: !5 is 0' );

    # Test min with larger matrix
    my $min_result = $m->min(2);
    is( $min_result->at(0, 0), 1, 'larger matrix: min(1, 2) is 1' );
    is( $min_result->at(0, 1), 0, 'larger matrix: min(0, 2) is 0' );
    is( $min_result->at(1, 1), 2, 'larger matrix: min(3, 2) is 2' );
    is( $min_result->at(2, 2), 2, 'larger matrix: min(5, 2) is 2' );

    # Test max with larger matrix
    my $max_result = $m->max(2);
    is( $max_result->at(0, 0), 2, 'larger matrix: max(1, 2) is 2' );
    is( $max_result->at(0, 1), 2, 'larger matrix: max(0, 2) is 2' );
    is( $max_result->at(1, 1), 3, 'larger matrix: max(3, 2) is 3' );
    is( $max_result->at(2, 2), 5, 'larger matrix: max(5, 2) is 5' );
});
}
say "1..$tests";
