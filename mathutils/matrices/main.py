import regex as re

from sympy import Add, Integer, Mul, Rational, Symbol, parse_expr, pprint, pretty, solve
from sympy.parsing.sympy_parser import T

from mathutils.parser import safe_eval
from .codec import Main
from .determinants import del_proportional_lines, del_zero_lines
from .rank import print_rank, rank
from .utils import SPECIAL_OPS, Matrix, parse_matrices


def print_result(raw: str, env: dict):
    processed = parse_matrices(raw).replace("^","**")
    try:
        result, env = safe_eval(processed, env)
    except (ValueError, NameError, TypeError, SyntaxError) as e:
        print(f"ERROR: {e}")
    else:
        if result is not None:
            env['vars']['ans'] = result
            pprint(result)
    return env

def matrices():
    env = {"classes": [Matrix, Symbol, Mul, Add, Rational, Integer], "vars": {}, "whitelist": [op[1].__name__ for op in SPECIAL_OPS], 'attrs': ['L', 'U']}
    raw = input(">> ").strip()
    while raw != 'q':
        rg_match = re.search(r"(rg|rang) ", raw)
        syms_match = re.search(r'syms (\w+( \w+)*)', raw)
        if raw == "":
            pass
        elif syms_match is not None:
            vars_list = syms_match.group(1).split(' ')
            for var in vars_list:
                env['vars'][var] = Symbol(var)
            parsed = None
        elif raw == "codec":
            Main().app()
        elif raw.startswith('adj '):
            parsed = raw.replace('adj ', 'adj(')+')'
            env = print_result(parsed, env)
        elif raw.startswith('det '):
            parsed = raw.replace('det ', 'det(')+')'
            env = print_result(parsed, env)
        elif raw.startswith('tr '):
            parsed = raw.replace('tr ', 'tr(')+')'
            env = print_result(parsed, env)
        elif raw.startswith('diag '):
            parsed = raw.replace('diag ', 'diag(')+')'
            env = print_result(parsed, env)
        elif rg_match is not None:
            A = parse_matrices(raw.removeprefix(rg_match.group(0)))
            if A is not None:
                A = del_proportional_lines(del_zero_lines(parse_expr(A)))
                try:
                    ranks = rank(A)
                    print_rank(ranks)
                except ValueError:
                    print("ERROR: Mismatched dimensions.")
        elif re.match(r"solve \S+", raw):
            clean = raw.removeprefix('solve ')
            try:
                systems = [parse_expr(x, transformations=T[1:5]+T[6]+T[8]+T[7]+T[9:]) for x in clean.split(',')]
                parsed = pretty(solve(systems))
                result = parsed.strip('{').strip('}').replace(', ', '\n')
                print(f'Soluciones:\n{result}')
            except Exception as e:
                print('ERROR:', e)
        else:
            env = print_result(raw, env)
        raw = input(">> ").strip()
