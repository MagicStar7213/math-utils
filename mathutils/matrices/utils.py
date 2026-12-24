import warnings
import regex as re
from sympy import MutableDenseMatrix, parse_expr, srepr
from sympy.parsing.sympy_parser import T
from mathutils.utils import parse_special_op


class Matrix(MutableDenseMatrix):
    @property
    def L(self):
        return self.LUdecomposition()[0]

    @property
    def U(self):
        return self.LUdecomposition()[1]

MATRIX_PATTERN = r"(\d+(x\d+)?)(\((([^()]|(?3))+)\))"
ZEROS_PATTERN = r"(?<=(?:[^A-Za-z0-9_]|^))O(\d+(x\d+)?)"
EYE_PATTERN = r"(?<=(?:[^A-Za-z0-9_]|^))I(\d+(x\d+)?)"
OPERATION_PATTERN = rf"((\()|)({MATRIX_PATTERN}|[^()]+)(?(2)\)|)"
ADJ_PATTERN = rf"adj {OPERATION_PATTERN}"
DET_PATTERN = rf"((\|)|(det ))((\()|)({MATRIX_PATTERN}|[^()]+)(?(5)\)|)(?(2)\|)"

def get_matrix(raw: str) -> Matrix | None:
    # TODO: Substitute variable names with actual sympy matrices
    raw_matrix = re.search(MATRIX_PATTERN, re.sub(r"\s{2,}", " ", raw))
    if raw_matrix:
        try:
            dimensions = tuple(map(int,raw_matrix.group(1).split('x')))
            if not 0 < len(dimensions) < 3:
                raise ValueError('Matrix dimensions introduced are not valid')
        except ValueError as e:
            print(f'Value error: {e}')
            return None
        else:
            if len(dimensions) == 1:
                dimensions += dimensions
            elts = [parse_expr(x, transformations=T[1:5]+T[6]+T[8]+T[7]+T[9:]) for x in raw_matrix.group(4).split(" ")]
            if len(elts) != dimensions[0]*dimensions[1]:
                print("Value error: Dimension mismatch. Check if you put the right dimensions or elements.")
                return None
            return Matrix(*dimensions,elts)

SPECIAL_OPS = [('adj', Matrix.cofactor_matrix), ('det', Matrix.det), ('tr', Matrix.trace), ('diag', Matrix.diagonalize), ('autoval', Matrix.eigenvals), ('svd', Matrix.singular_value_decomposition), ('singval', Matrix.singular_values)]

def parse_matrices(raw: str) -> str:
    parsed = raw[:]
    for op in SPECIAL_OPS:
        for orig, evaluatable in parse_special_op(op[0], parsed):
            matrix = parse_matrices(evaluatable)
            if matrix is not None:
                func = '.'+op[1].__name__+'()'
                parsed = parsed.replace(orig, matrix+func)
    for matrix_match in re.finditer(MATRIX_PATTERN, raw):
        matrix = get_matrix(matrix_match.group(0))
        if matrix is not None:
            matrix_str = f'Matrix({matrix.shape[0]},{matrix.shape[1]},{matrix.flat()})'
            parsed = parsed.replace(matrix_match.group(0), matrix_str)
    for zero in re.finditer(ZEROS_PATTERN, raw):
        try:
            dimensions = tuple(map(int,zero.group(1).split('x')))
            if not 0 < len(dimensions) < 3:
                raise ValueError('Matrix dimensions introduced are not valid')
        except ValueError as e:
            print(f'Value error: {e}')
        else:
            parsed = parsed.replace(zero.group(0), srepr(Matrix.zeros(dimensions[0], dimensions[1] if len(dimensions) == 2 else dimensions[0])))
    for eye in re.finditer(EYE_PATTERN, raw):
        try:
            dimensions = tuple(map(int,eye.group(1).split('x')))
            if not 0 < len(dimensions) < 3:
                raise ValueError('Matrix dimensions introduced are not valid')
        except ValueError as e:
            print(f'Value error: {e}')
        else:
            parsed = parsed.replace(eye.group(0), srepr(Matrix.eye(dimensions[0])))
    return parsed

def matrix_is_zero(x):
    result = x.is_zero
    if result is None:
        warnings.warn(f"Zero testing of {x} evaluated into None")
    return result

def decompose_matrix(matrix_list: list[Matrix]) -> list[Matrix]:
    return_list: list[Matrix] = []
    for A in matrix_list:
        shape = A.shape
        minors_list: list[Matrix] = []
        for row in range(shape[0]):
            for col in range(shape[1]):
                rowlist = list(range(shape[0]))
                collist = list(range(shape[1]))
                if shape[0] > shape[1]:
                    rowlist.remove(row)
                elif shape[1] > shape[0]:
                    collist.remove(col)
                else:
                    rowlist.remove(row)
                    collist.remove(col)
                minor = A.extract(rowlist, collist)
                if minor not in minors_list:
                    minors_list.append(minor)
        return_list.extend(minors_list)
    return return_list
