from sympy import Expr, Integer, Symbol, ordered, solve
from .determinants import del_proportional_lines, del_zero_lines, extract_common_factor
from .utils import Matrix, decompose_matrix


def rank(A: Matrix, minors_list:list[Matrix] | None = None, unequalities: list[Expr] | None = None, symbols: list[Symbol] | None=None) -> list[tuple[tuple[Symbol, Expr | list[Expr]], int | list]] | int:
    if A == Matrix.zeros(*A.shape):
        return 0
    A_work = extract_common_factor(del_proportional_lines(del_zero_lines(A)))[1]
    if A_work.is_symbolic():
        if minors_list is None:
            minors_list = []
            if A_work.shape[0] != A_work.shape[1]:
                minors_list = decompose_matrix([A_work])
                while not all(minor.is_square for minor in minors_list):
                    square_minors = [minor for minor in minors_list if minor.is_square]
                    non_square_minors = [minor for minor in minors_list if not minor.is_square]
                    minors_list = decompose_matrix(non_square_minors) + square_minors
            else:
                minors_list = [A_work]
        if symbols is None:
            symbols = list(ordered(A_work.free_symbols))
        symbol = symbols[0]
        zero_values: list[Expr] = []
        for minor in minors_list:
            if not Expr(minor.det()).is_number and symbol in Expr(minor.det()).free_symbols:
                for root in solve(minor.det(), symbol):
                    if all(Matrix(m.subs(symbol, root)).det() == 0 or not Expr(Matrix(m.subs(symbol, root)).det()).is_number for m in [M for M in minors_list if M != minor]) and root not in zero_values:
                        if unequalities is None or root not in unequalities:
                            zero_values.append(root)
        if A_work.subs(symbol,0).is_zero_matrix and Integer(0) not in zero_values:
            zero_values.append(Integer(0))
        if zero_values:
            ranks: list[tuple[tuple[Symbol, Expr | list[Expr]], int | list]] = []
            new_unequalities = zero_values + (unequalities if unequalities else [])
            syms_new: list[Symbol] = [x for x in symbols if x != symbol]
            ranks.append(((symbol, new_unequalities), rank(A_work, minors_list, new_unequalities, syms_new) if syms_new else A_work.rank()))
            for root in zero_values:
                B = Matrix(A_work.subs(symbol, root))
                syms_new: list[Symbol] = [x for x in symbols if x != symbol]
                ranks.append(((symbol, root), rank(B, [minor.subs(symbol, root) for minor in minors_list], None, syms_new) if syms_new else B.rank()))
            return ranks
        else:
            return A_work.rank()
    else:
        return A_work.rank()

def print_rank(ranks: list[tuple[tuple[Symbol, Expr | list[Expr]], int | list]] | int, indents: int = 0):
    indentation = "".join(["  " for _ in range(indents)])
    pref = "["
    suff = "]"
    if isinstance(ranks, list):
        caso_1 = ranks[0]
        print(f"""{indentation}Caso 1, si {caso_1[0][0]} ≠ {str(caso_1[0][1]).removeprefix(pref).removesuffix(suff).replace("'","")}:""")
        print_rank(caso_1[1],indents+1)
        for caso in ranks[1:]:
            print(f"{indentation}Caso {ranks.index(caso)+1} si {caso[0][0]} = {caso[0][1]}:")
            print_rank(caso[1],indents+1)
    else:
        print(indentation+f'El rango de A = {ranks}')