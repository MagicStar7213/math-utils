from sympy import Expr, LessThan, Mul, Pow, Rational, nan, gcd
from .utils import Matrix


def del_zero_lines(matrix: Matrix) -> Matrix:
    new_matrix = matrix.copy()
    for row in range(matrix.shape[0])[::-1]:
        if matrix.row(row) == Matrix.zeros(1, new_matrix.shape[1]):
            new_matrix.row_del(row)
    for col in range(matrix.shape[1])[::-1]:
        if matrix.col(col) == Matrix.zeros(new_matrix.shape[0],1):
            new_matrix.col_del(col)
    return new_matrix

def del_proportional_lines(matrix: Matrix) -> Matrix:
    new_matrix = matrix.copy()
    del_rows:list[int] = []
    for row in range(matrix.shape[0]):
        if row not in del_rows:
            for row1 in range(matrix.shape[0]):
                if row == row1:
                    pass
                else:
                    k:list[Expr] = []
                    for col in range(matrix.shape[1]):
                        if Expr(matrix[row,col]).is_number and Expr(matrix[row1,col]).is_number:
                            k.append(Rational(matrix[row,col], matrix[row1,col]))
                        elif Expr(matrix[row,col]).is_number:
                            k.append(Mul(matrix[row,col],Pow(matrix[row1,col],-1)))
                        elif Expr(matrix[row1,col]).is_number:
                            k.append(Mul(Rational(1,matrix[row1,col]),matrix[row,col]))
                    if k.count(nan) != len(k) and k.count(k[0]) == len(k) and row1 not in del_rows:
                        if not Expr(matrix[row,0]).free_symbols and not Expr(matrix[row1,0]).free_symbols:
                            del_rows.append(row1 if LessThan(matrix[row,0], matrix[row1,0]) else row)
    del_rows.reverse()
    for r in del_rows:
        new_matrix.row_del(r)
    del_cols:list[int] = []
    for col in range(matrix.shape[1]):
        if col not in del_cols:
            for col1 in range(matrix.shape[1]):
                if col == col1:
                    pass
                else:
                    k:list[Expr] = []
                    for row in range(matrix.shape[0]):
                        if Expr(matrix[row,col]).is_number and Expr(matrix[row,col1]).is_number:
                            k.append(Rational(matrix[row,col], matrix[row,col1]))
                        elif Expr(matrix[row,col]).is_number:
                            k.append(Mul(matrix[row,col],Pow(matrix[row,col1],-1)))
                        elif Expr(matrix[row,col1]).is_number:
                            k.append(Mul(Rational(1,matrix[row,col1]),matrix[row,col]))
                    if k.count(nan) != len(k) and k.count(k[0]) == len(k) and col1 not in del_cols:
                        if not Expr(matrix[0,col]).free_symbols and not Expr(matrix[0,col1]).free_symbols:
                            del_cols.append(col1 if LessThan(matrix[0,col], matrix[0,col1]) else col)
    del_cols.reverse()
    for c in del_cols:
        new_matrix.col_del(c)
    return new_matrix

def extract_common_factor(matrix: Matrix) -> tuple[Expr,Matrix]:
    common_factor = gcd(matrix.flat())
    new_matrix = (1/common_factor) * matrix
    return (common_factor, new_matrix)
