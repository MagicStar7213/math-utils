"""Tests de construcción y parseo de matrices."""

from __future__ import annotations

import pytest
from sympy import Float, Rational, Symbol

from mathutils.matrices.utils import Matrix, get_matrix, parse_matrices

from helpers.assertions import assert_matrix_equal


class TestMatrixConstruction:
    def test_explicit_dimensions(self):
        result = get_matrix("2x3(1 2 3 4 5 6)")
        assert_matrix_equal(result, Matrix([[1, 2, 3], [4, 5, 6]]), "2x3")

    def test_square_shorthand(self):
        result = get_matrix("2(1 2 3 4)")
        assert_matrix_equal(result, Matrix([[1, 2], [3, 4]]), "cuadrado 2x2")

    def test_one_by_one(self):
        result = get_matrix("1(5)")
        assert_matrix_equal(result, Matrix([[5]]), "1x1")

    def test_one_by_one_explicit(self):
        result = get_matrix("1x1(5)")
        assert_matrix_equal(result, Matrix([[5]]), "1x1 explícito")

    def test_negative_values(self):
        result = get_matrix("2x2(-1 -2 -3 -4)")
        assert_matrix_equal(result, Matrix([[-1, -2], [-3, -4]]), "negativos")

    def test_fraction_values(self):
        result = get_matrix("2x2(1/2 2 3 4)")
        assert_matrix_equal(result, Matrix([[Rational(1, 2), 2], [3, 4]]), "fracciones")

    def test_decimal_values(self):
        result = get_matrix("2x2(1.5 2 3 4)")
        assert_matrix_equal(result, Matrix([[Float("1.5"), 2], [3, 4]]), "decimales")

    def test_symbolic_values(self):
        result = get_matrix("2x3(x y z 4 5 6)")
        assert_matrix_equal(
            result,
            Matrix([[Symbol("x"), Symbol("y"), Symbol("z")], [4, 5, 6]]),
            "símbolos",
        )

    def test_expression_values(self):
        result = get_matrix("2x2(3y+4 -x 1 2)")
        assert_matrix_equal(
            result,
            Matrix([[3 * Symbol("y") + 4, -Symbol("x")], [1, 2]]),
            "expresiones",
        )

    def test_nested_parentheses_in_element(self):
        result = get_matrix("2x2((1+1) 2 3 4)")
        assert_matrix_equal(result, Matrix([[2, 2], [3, 4]]), "paréntesis anidados")

    def test_multiple_spaces_are_collapsed(self):
        result = get_matrix("2x2(1   2  3 4)")
        assert_matrix_equal(result, Matrix([[1, 2], [3, 4]]), "espacios múltiples")

    def test_plus_sign_in_element(self):
        result = get_matrix("2x2(1 +2 3 -4)")
        assert_matrix_equal(result, Matrix([[1, 2], [3, -4]]), "signos")


class TestMatrixErrors:
    def test_too_few_elements(self, capsys):
        result = get_matrix("2x2(1 2 3)")
        assert result is None
        assert "Dimension mismatch" in capsys.readouterr().out

    def test_too_many_elements(self, capsys):
        result = get_matrix("2x2(1 2 3 4 5)")
        assert result is None
        assert "Dimension mismatch" in capsys.readouterr().out

    def test_commas_are_not_element_separators(self, capsys):
        result = get_matrix("2x2(1,2,3,4)")
        assert result is None
        assert "Dimension mismatch" in capsys.readouterr().out

    def test_uppercase_x_is_not_a_dimension(self, capsys):
        result = get_matrix("2X3(1 2 3 4 5 6)")
        assert result is None
        assert "Dimension mismatch" in capsys.readouterr().out

    def test_leading_space_inside_parentheses_raises(self):
        # Los elementos vacíos que genera un espacio inicial no se validan.
        with pytest.raises(SyntaxError):
            get_matrix("2x2( 1 2 3 4 )")

    def test_trailing_space_inside_parentheses_raises(self):
        with pytest.raises(SyntaxError):
            get_matrix("2x2(1 2 3 4 )")

    def test_missing_closing_parenthesis_returns_none(self):
        assert get_matrix("2x2(1 2 3 4") is None

    def test_zero_dimensions(self):
        result = get_matrix("0x3(1)")
        assert result is None


class TestParseMatrices:
    def test_parse_single_matrix(self):
        assert parse_matrices("2x3(1 2 3 4 5 6)") == "Matrix(2,3,[1, 2, 3, 4, 5, 6])"

    def test_parse_square_matrix(self):
        assert parse_matrices("2(1 2 3 4)") == "Matrix(2,2,[1, 2, 3, 4])"

    def test_parse_multiple_matrices(self):
        parsed = parse_matrices("2(1 2 3 4)+2(5 6 7 8)")
        assert parsed.count("Matrix(") == 2
        assert "Matrix(2,2,[1, 2, 3, 4])" in parsed
        assert "Matrix(2,2,[5, 6, 7, 8])" in parsed

    def test_zero_matrix(self):
        parsed = parse_matrices("O3x4")
        assert "Matrix" in parsed
        assert parsed.count("Integer(0)") == 12

    def test_identity_matrix(self):
        parsed = parse_matrices("I3")
        assert "Matrix" in parsed
        assert parsed.count("Integer(1)") == 3
        assert parsed.count("Integer(0)") == 6

    def test_identity_with_explicit_dimensions(self):
        parsed = parse_matrices("I4x4")
        assert "Matrix" in parsed
        assert parsed.count("Integer(1)") == 4

    def test_failed_matrix_is_left_unchanged(self, capsys):
        raw = "2x2(1 2 3)"
        assert parse_matrices(raw) == raw
        assert "Dimension mismatch" in capsys.readouterr().out

    def test_identity_substring_does_not_corrupt_names(self):
        # El patrón I<n> se aplica como subcadena y puede romper nombres.
        assert parse_matrices("MI3") == "MI3"

    def test_special_op_does_not_corrupt_matrix_name(self):
        parsed = parse_matrices("det(2(1 2 3 4))")
        assert "Matrix(2,2,[1, 2, 3, 4])" in parsed
        assert "Mai." not in parsed
        assert ".det()" in parsed

    def test_trace_special_op_does_not_corrupt_matrix_name(self):
        parsed = parse_matrices("tr(2(1 2 3 4))")
        assert parsed.startswith("Matrix(2,2,[1, 2, 3, 4])")
        assert ".trace()" in parsed

    def test_adj_special_op_accepts_space_form(self):
        raw = "adj 2(1 2 3 4)"
        if raw.startswith('adj '):
            parsed = raw.replace('adj ', 'adj(')+')'
        elif raw.startswith('det '):
            parsed = raw.replace('det ', 'det(')+')'
        elif raw.startswith('tr '):
            parsed = raw.replace('tr ', 'tr(')+')'
        elif raw.startswith('diag '):
            parsed = raw.replace('diag ', 'diag(')+')'
        else:
            parsed = raw[:]
        parsed = parse_matrices(parsed)
        assert "Matrix(2,2,[1, 2, 3, 4])" in parsed
        assert "cofactor_matrix" in parsed

    def test_zero_matrix_inside_expression(self):
        parsed = parse_matrices("O2+2(1 2 3 4)")
        assert "Matrix" in parsed
        assert parsed.count("Matrix") == 2
