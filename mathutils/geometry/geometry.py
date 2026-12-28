import regex as re
from sympy import N, Symbol, acos, asin, atan, parse_expr, Equality, Expr, Point3D, pi, solve, Plane, Line3D
from sympy.abc import x, y ,z
from sympy.parsing.sympy_parser import T
from mathutils.parser import construct_string, safe_eval
from mathutils.utils import parse_special_op
from .operations import rel_pos, sym_point
from .vector import Vector


class VPlane(Plane):
    def __new__(cls, p1, normal_vector: Vector):
        return super().__new__(cls, p1, normal_vector=normal_vector.components)

def relpos(raw: str, env: dict):
    split = raw.split(',')
    relp: list[Point3D | Line3D | VPlane] = []
    for geomid in split:
        processed, env = process_geometry(geomid, env)
        if processed:
            relp.append(processed)
    relative_position = rel_pos(*relp)
    return (relative_position, env)

def angle(raw: str, env: dict):
    if '(' in raw:
        split = raw.split('),(')
        split[0] += ')'
        split[1] = '(' + split[1]
    else:
        split = raw.split(',')
    ang: list[Line3D | VPlane] = []
    for geomid in split:
        processed, env = process_geometry(geomid, env)
        if processed and not isinstance(processed, Point3D): 
            ang.append(processed)
    try:
        result_angle = ang[0].angle_between(ang[1])
    except AttributeError:
        result_angle = ang[1].angle_between(ang[0])
    result_angle = str(N(result_angle) if isinstance(result_angle, (asin,acos,atan))
                    else N(2*pi+result_angle) if N(result_angle) < 0 else str(result_angle))
    return (result_angle, env)

def distance(raw: str, env: dict):
    split = raw.split(",")
    dist: list[Line3D | VPlane | Point3D] = []
    for geomid in split:
        processed, env = process_geometry(geomid, env)
        if processed:
            dist.append(processed)
    result_distance = dist[0].distance(dist[1])
    num_distance = int(N(result_distance)) if float(N(result_distance)).is_integer() else float(N(result_distance))
    # str_distance = f'{str(result_distance)}{f" ({num_distance})" if str(num_distance) != str(result_distance) else ""}'
    str_distance = str(result_distance)
    return (str_distance, env)

def sim(raw: str, env: dict):
    split = raw.split(",")
    simg: list[Line3D | VPlane | Point3D] = []
    sim_point = ''
    for geomid in split:
        processed, env = process_geometry(geomid, env)
        if processed:
            simg.append(processed)
    if len(simg) == 2 and any(isinstance(i,Point3D) for i in simg):
        p = next(i for i in simg if isinstance(i, Point3D))
        r = next(i for i in simg if isinstance(i, (Line3D, VPlane)))
        try:
            sim_point = sym_point(p, r)
        except ValueError as e:
            print('ERROR:', e)
            return (raw, env)
    return (sim_point, env)

def length(raw: str, env: dict):
    clean = raw.removeprefix('||').removesuffix('||')
    processed, env = process_geometry(clean, env)
    result_length = ''
    if isinstance(processed, Vector):
        result_length = str(processed.norm())
    else:
        print("Value error: You can't get the length of that.")
    return (result_length, env)

def str_to_list(raw: str) -> list[str | list] | tuple[str, list[Expr]]:
    """Converts user input into a machine-readable list of strings"""
    stack: list[list[str | list]] = [[]]
    current: list[str | list] = stack[-1]
    for char in raw:
        if char == "(":
            new_list = []
            current.append(new_list)
            stack.append(new_list)
            current = new_list

        elif char == ")":
            stack.pop()
            current = stack[-1]
        else:
            if char.isdigit() and current and current[-1] == "-":
                current[-1] = f"-{char}"
            elif char == ",":
                pass
            else:
                current.append(char)
                if char == ":":
                    var = current.copy()
                    current.clear()
                    current.extend(["".join(list(map(str, var[:-1]))), "="])
                    current.append(raw[raw.index(char) + 1 :].split(","))
                    break
    return stack[0]

def get_plane(eq: Equality) -> VPlane:
    """Extracts the plane from an equation"""
    def_point:dict[Symbol,(int | Expr)] = {x:0,y:0,z:0}
    coeffs: list[tuple[Symbol, Expr]] = [(i, eq.lhs.coeff(i)) for i in [x, y, z] if eq.lhs.coeff(i) != 0] # type: ignore
    if len(coeffs) == 1:
        var = coeffs[0][0]
        point = def_point.copy()
        point.update({var: solve(eq.subs(*[(i, 0) for i in [x, y, z] if i != var]))[0]})
        p1 = Point3D(*[v for (_,v) in point.items()])
    elif len(coeffs) == 2:
        variables = [i[0] for i in coeffs]
        point = def_point.copy()
        point.update({variables[1]: solve(eq.subs([(i, 0) for i in [x, y, z] if i != variables[1]]), variables[1])[0]})
        p1 = Point3D(*[v for (_, v) in point.items()])
    else:
        p1 = Point3D(0,0, solve(eq.subs([(x,0),(y,0)]),z)[0])
    
    return VPlane(p1, normal_vector=Vector(eq.lhs.coeff(x), eq.lhs.coeff(y), eq.lhs.coeff(z))) # type: ignore

def parse_equations(raw: list[str | list] | tuple[str, list[Expr]], env: dict):
    """Extracts equations from a list of strings"""
    parsed: list[str | list | Point3D | Line3D | VPlane] = []
    parsed += list(raw).copy()
    if isinstance(raw, tuple):
        parsed.insert(-1, '=')
        parsed[-1] = Point3D(*raw[1])
    else:
        if construct_string(raw) in env['vars']:
            return construct_string(raw)
        else:
            transformations = T[1:5]+T[6]+T[8]+T[7]+T[9:]
            raw_equations: list[Equality] = [parse_expr(eq, transformations=transformations) for eq in raw[-1]]
            equations: list[Equality] = [Equality(eq.lhs - eq.rhs,0) for eq in raw_equations] # type: ignore
            if len(equations) == 1:
                eq = equations[0]
                parsed[-1] = get_plane(eq)
            elif len(equations) == 2:
                line = get_plane(equations[0]).intersection(get_plane(equations[1]))
                parsed[-1] = '' if not line else line[0] # type: ignore
            else:
                raise ValueError('Objects defined by more than 2 equations are not supported')
    return list(map(str, parsed))

SPECIAL_OPS = [('relpos', relpos), ('<', angle), (r'd(?=\()', distance), ('sim', sim)]

def process_geometry(raw: str, env: dict):
    """Centralizes all user input processing and executing"""
    try:
        if ":" in raw and "=" in raw:
            lst = str_to_list(raw)
            equations = parse_equations(lst, env)
            code = equations if isinstance(equations,str) else construct_string(equations) # type: ignore
        else:
            code = raw[:]
            points = list(re.finditer(r"[A-Z]+\([^, ]+(,( )?[^, ]+)*\)", raw))
            if 0 < len(points) < 2:
                separated = raw.split("(")
                separated[-1] = separated[-1].removesuffix(")")
                point = (separated[0], tuple(parse_expr(i) for i in separated[-1].split(",")))
                code = f"{point[0]}=Point3D{point[1]}"
            elif len(points) >= 2:
                raise ValueError("A Point cannot be defined by another point")
            for length_match in re.finditer(r'\|\|[^\|\|]+\|\|', code):
                length_processed, env = length(length_match.group(0), env)
                code = code.replace(length_match.group(0), length_processed)
            for op in SPECIAL_OPS:
                for orig, evaluatable in parse_special_op(op[0], code):
                    parsed, env = op[1](evaluatable, env)
                    if op[0] == 'relpos': # Añadir longitud con formato bonito
                        return parsed, env
                    if parsed is not None:
                        code = code.replace(orig, parsed)

        processed, env = safe_eval(code, env)
    except SyntaxError as e:
        print(f'Syntax error: {e}')
        return None, env
    except TypeError as e:
        print(f'Type error: {e}')
        return None, env
    except ValueError as e:
        print(f'Value error: {e}')
        return None, env
    except NameError as e:
        print(f'Name error: {e}')
        return None, env
    except ZeroDivisionError:
        print('Error: No se puede dividir entre 0')
        return None, env
    return processed, env
