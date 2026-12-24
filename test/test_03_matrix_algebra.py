"""Tests de las operaciones básicas con matrices."""

from __future__ import annotations

from sympy import Rational, Symbol

from mathutils.matrices.main import print_result
from mathutils.matrices.utils import Matrix

from helpers.assertions import assert_matrix_equal, assert_no_traceback
from helpers.envs import matrix_env


def evaluate(code: str, env: dict | None = None):
    env = env or matrix_env()
    env = print_result(code, env)
    return env["vars"].get("ans"), env


class TestBasicOperations:
    def test_addition(self):
        result, _ = evaluate("2(1 2 3 4)+2(5 6 7 8)")
        assert_matrix_equal(result, Matrix([[6, 8], [10, 12]]), "suma")

    def test_subtraction(self):
        result, _ = evaluate("2(1 2 3 4)-2(5 6 7 8)")
        assert_matrix_equal(result, Matrix([[-4, -4], [-4, -4]]), "resta")

    def test_multiplication(self):
        result, _ = evaluate("2(1 2 3 4)*2(5 6 7 8)")
        assert_matrix_equal(result, Matrix([[19, 22], [43, 50]]), "producto")

    def test_scalar_multiplication_right(self):
        result, _ = evaluate("2(1 2 3 4)*3")
        assert_matrix_equal(result, Matrix([[3, 6], [9, 12]]), "escalar derecha")

    def test_scalar_multiplication_left(self):
        result, _ = evaluate("3*2(1 2 3 4)")
        assert_matrix_equal(result, Matrix([[3, 6], [9, 12]]), "escalar izquierda")

    def test_scalar_division(self):
        result, _ = evaluate("2(2 4 6 8)/2")
        assert_matrix_equal(result, Matrix([[1, 2], [3, 4]]), "división escalar")

    def test_unary_minus(self):
        result, _ = evaluate("-2(1 2 3 4)")
        assert_matrix_equal(result, Matrix([[-1, -2], [-3, -4]]), "menos unario")

    def test_zero_power_is_identity(self):
        result, _ = evaluate("2(1 2 3 4)^0")
        assert_matrix_equal(result, Matrix([[1, 0], [0, 1]]), "potencia cero")

    def test_square_power(self):
        result, _ = evaluate("2(1 2 3 4)^2")
        assert_matrix_equal(result, Matrix([[7, 10], [15, 22]]), "potencia dos")

    def test_square_power_double_star(self):
        result, _ = evaluate("2(1 2 3 4)**2")
        assert_matrix_equal(result, Matrix([[7, 10], [15, 22]]), "potencia doble")

    def test_negative_power_is_inverse(self):
        result, _ = evaluate("2(1 2 3 4)^-1")
        assert_matrix_equal(
            result,
            Matrix([[Rational(-2), 1], [Rational(3, 2), Rational(-1, 2)]]),
            "inversa",
        )

    def test_transpose_with_caret(self):
        result, _ = evaluate("2(1 2 3 4)^T")
        assert_matrix_equal(result, Matrix([[1, 3], [2, 4]]), "transpuesta")

    def test_transpose_with_double_star(self):
        result, _ = evaluate("2(1 2 3 4)**T")
        assert_matrix_equal(result, Matrix([[1, 3], [2, 4]]), "transpuesta")


class TestVariablesAndState:
    def test_assignment_and_reuse(self):
        env = matrix_env()
        _, env = evaluate("A=2(1 2 3 4)", env)
        _, env = evaluate("B=2(5 6 7 8)", env)
        result, _ = evaluate("A*B", env)
        assert_matrix_equal(result, Matrix([[19, 22], [43, 50]]), "variables")

    def test_ans_is_stored(self):
        _, env = evaluate("2+3")
        assert env["vars"]["ans"] == 5

    def test_ans_can_be_reused(self):
        _, env = evaluate("2+3")
        result, _ = evaluate("ans*2", env)
        assert result == 10

    def test_ans_is_overwritten(self):
        _, env = evaluate("2+3")
        _, env = evaluate("4+5")
        assert env["vars"]["ans"] == 9

    def test_transpose_variable(self):
        env = matrix_env()
        _, env = evaluate("A=2(1 2 3 4)", env)
        result, _ = evaluate("A^T", env)
        assert_matrix_equal(result, Matrix([[1, 3], [2, 4]]), "transpuesta de variable")

    def test_identity_matrix(self):
        result, _ = evaluate("I2")
        assert_matrix_equal(result, Matrix([[1, 0], [0, 1]]), "identidad")

    def test_zero_matrix(self):
        result, _ = evaluate("O2")
        assert_matrix_equal(result, Matrix([[0, 0], [0, 0]]), "matriz cero")

    def test_identity_times_matrix(self):
        result, _ = evaluate("I2*2(1 2 3 4)")
        assert_matrix_equal(result, Matrix([[1, 2], [3, 4]]), "identidad por matriz")

    def test_zero_plus_matrix(self):
        result, _ = evaluate("O2+2(1 2 3 4)")
        assert_matrix_equal(result, Matrix([[1, 2], [3, 4]]), "cero más matriz")


class TestErrors:
    def test_addition_dimension_mismatch(self, capsys):
        result, _ = evaluate("2(1 2 3 4)+3(1 2 3 4 5 6 7 8 9)")
        assert result is None
        output = capsys.readouterr().out
        assert "ERROR" in output
        assert_no_traceback(output)

    def test_multiplication_dimension_mismatch(self, capsys):
        result, _ = evaluate("2x3(1 2 3 4 5 6)*2x3(1 2 3 4 5 6)")
        assert result is None
        assert "ERROR" in capsys.readouterr().out

    def test_division_by_matrix_is_rejected(self, capsys):
        result, _ = evaluate("2(2 4 6 8)/2(1 0 0 1)")
        assert result is None
        output = capsys.readouterr().out
        assert "ERROR" in output
        assert_no_traceback(output)

    def test_matrix_plus_scalar_is_rejected(self, capsys):
        result, _ = evaluate("2(1 2 3 4)+1")
        assert result is None
        assert "ERROR" in capsys.readouterr().out

    def test_unknown_variable_reports_error(self, capsys):
        result, _ = evaluate("A+1")
        assert result is None
        output = capsys.readouterr().out
        assert "ERROR" in output
        assert_no_traceback(output)

    def test_syntax_error_reports_error(self, capsys):
        result, _ = evaluate("2(1 2 3 4)+")
        assert result is None
        assert "ERROR" in capsys.readouterr().out


class TestMixedExpressions:
    def test_scalar_symbol_times_matrix(self):
        env = matrix_env()
        env["vars"]["x"] = Symbol("x")
        result, _ = evaluate("2*x*2(1 2 3 4)", env)
        assert_matrix_equal(
            result, Matrix([[2 * Symbol("x"), 4 * Symbol("x")], [6 * Symbol("x"), 8 * Symbol("x")]]),
            "símbolo por matriz",
        )

    def test_matrix_with_symbolic_elements(self):
        env = matrix_env()
        env["vars"]["x"] = Symbol("x")
        result, _ = evaluate("2x2(x 1 2 3)", env)
        assert_matrix_equal(
            result,
            Matrix([[Symbol("x"), 1], [2, 3]]),
            "elementos simbólicos",
        )

    def test_combined_user_style_expression(self):
        env = matrix_env()
        env["vars"]["x"] = Symbol("x")
        env["vars"]["z"] = Symbol("z")
        result, _ = evaluate("2*(x+z)*2x3(1 2 3 3*x 4 4*z^3)", env)
        assert_matrix_equal(
            result,
            Matrix(
                [
                    [2 * Symbol("x") + 2 * Symbol("z"), 4 * Symbol("x") + 4 * Symbol("z"), 6 * Symbol("x") + 6 * Symbol("z")],
                    [6 * Symbol("x") ** 2 + 6 * Symbol("x") * Symbol("z"), 8 * Symbol("x") + 8 * Symbol("z"), 8 * Symbol("x") * Symbol("z") ** 3 + 8 * Symbol("z") ** 4],
                ]
            ),
            "expresión combinada",
        )

    def test_combined_expression_with_zero_dimensions(self):
        env = matrix_env()
        env["vars"]["x"] = Symbol("x")
        env["vars"]["z"] = Symbol("z")
        result, _ = evaluate("2*(x+z)*2x3(1 2 3 3*x 4 4*z^3)+O2x3", env)
        assert result.shape == (2, 3)

    def test_combined_expression_with_bad_identity_dimensions(self, capsys):
        env = matrix_env()
        env["vars"]["x"] = Symbol("x")
        env["vars"]["z"] = Symbol("z")
        result, _ = evaluate("2*(x+z)*2x3(1 2 3 3*x 4 4*z^3)+I3", env)
        assert result is None
        output = capsys.readouterr().out
        assert "ERROR" in output
        assert_no_traceback(output)
