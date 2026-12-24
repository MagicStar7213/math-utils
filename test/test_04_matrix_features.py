"""Tests de determinantes, adjuntas, trazas, LU y rango desde la CLI."""

from __future__ import annotations

import pytest

from mathutils.matrices.determinants import (
    del_proportional_lines,
    del_zero_lines,
    extract_common_factor,
)
from mathutils.matrices.utils import Matrix

from helpers.assertions import assert_matrix_equal, assert_no_traceback


class TestDeterminant:
    def test_determinant_of_variable(self, matrix_cli):
        result = matrix_cli(["A=2(1 2 3 4)", "det A", "q"])
        assert "-2" in result.stdout

    def test_determinant_of_literal_matrix(self, matrix_cli):
        result = matrix_cli(["det 2(1 2 3 4)", "q"])
        assert "-2" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_determinant_of_symbolic_variable(self, matrix_cli):
        result = matrix_cli(["syms x", "A=2(1 2 x 4)", "det A", "q"])
        assert "4" in result.stdout
        assert "x" in result.stdout

    def test_determinant_of_non_square_matrix(self, matrix_cli):
        result = matrix_cli(["A=2x3(1 2 3 4 5 6)", "det A", "q"])
        assert "ERROR" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)


class TestAdjugate:
    def test_adjugate_of_variable(self, matrix_cli):
        result = matrix_cli(["A=2(1 2 3 4)", "adj A", "q"])
        assert "ERROR" not in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_adjugate_of_literal_matrix(self, matrix_cli):
        result = matrix_cli(["adj 2(1 2 3 4)", "q"])
        assert "ERROR" not in result.stdout
        assert_no_traceback(result.stdout, result.stderr)


class TestTraceAndDiagonalization:
    def test_trace_of_variable(self, matrix_cli):
        result = matrix_cli(["A=2(1 2 3 4)", "tr A", "q"])
        assert "5" in result.stdout

    def test_trace_of_literal_matrix(self, matrix_cli):
        result = matrix_cli(["tr 2(1 2 3 4)", "q"])
        assert "5" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_diagonalization_of_variable(self, matrix_cli):
        result = matrix_cli(["A=2(2 0 0 3)", "diag A", "q"])
        assert "2" in result.stdout
        assert "3" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_diagonalization_of_literal_matrix(self, matrix_cli):
        result = matrix_cli(["diag 2(2 0 0 3)", "q"])
        assert "2" in result.stdout
        assert "3" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)


class TestLU:
    def test_lower_triangular(self, matrix_cli):
        result = matrix_cli(["A=3(1 2 3 4 1 2 6 -1 9)", "A.L", "q"])
        assert "1" in result.stdout
        assert "4" in result.stdout
        assert "6" in result.stdout

    def test_upper_triangular(self, matrix_cli):
        result = matrix_cli(["A=3(1 2 3 4 1 2 6 -1 9)", "A.U", "q"])
        assert "2" in result.stdout
        assert "-7" in result.stdout
        assert "67/7" in result.stdout

    def test_lu_of_literal_matrix(self, matrix_cli):
        result = matrix_cli(["3(1 2 3 4 1 2 6 -1 9).L", "q"])
        assert "1" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_lu_on_non_square_matrix(self, matrix_cli):
        # sympy permite la descomposición LU de matrices rectangulares; el
        # programa no valida que la matriz sea cuadrada.
        result = matrix_cli(["2x3(1 2 3 4 5 6).L", "q"])
        assert "ERROR" not in result.stdout
        assert_no_traceback(result.stdout, result.stderr)


class TestRankCommand:
    @pytest.mark.parametrize(
        "command",
        ["rg", "rang"],
        ids=["MAT-RANK-01", "MAT-RANK-02"],
    )
    def test_rank_command_variants(self, matrix_cli, command):
        result = matrix_cli([f"{command} 3(1 2 3 4 5 6 7 8 9)", "q"])
        assert "El rango de A = 2" in result.stdout

    def test_rank_of_zero_matrix(self, matrix_cli):
        result = matrix_cli(["rg O3", "q"])
        assert "El rango de A = 0" in result.stdout

    def test_rank_of_variable(self, matrix_cli):
        result = matrix_cli(["A=2(1 2 3 4)", "rg A", "q"])
        assert "El rango de A = 2" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_rank_of_symbolic_matrix(self, matrix_cli):
        result = matrix_cli(["syms a", "rg 2(1 a a 1)", "q"])
        assert "Caso 1" in result.stdout
        assert "Caso 2" in result.stdout
        assert "Caso 3" in result.stdout


class TestMatrixHelpers:
    def test_delete_zero_lines(self):
        result = del_zero_lines(Matrix([[1, 2], [0, 0]]))
        assert_matrix_equal(result, Matrix([[1, 2]]), "filas cero")

    def test_delete_zero_columns(self):
        result = del_zero_lines(Matrix([[1, 0], [2, 0]]))
        assert_matrix_equal(result, Matrix([[1], [2]]), "columnas cero")

    def test_delete_proportional_rows(self):
        result = del_proportional_lines(Matrix([[1, 2], [2, 4]]))
        assert result.shape[0] == 1
        assert result.shape[1] == 1

    def test_extract_common_factor(self):
        factor, matrix = extract_common_factor(Matrix([[2, 4], [6, 8]]))
        assert factor == 2
        assert_matrix_equal(matrix, Matrix([[1, 2], [3, 4]]), "factor común")

    def test_extract_common_factor_without_common_factor(self):
        _, matrix = extract_common_factor(Matrix([[1, 2], [3, 4]]))
        assert_matrix_equal(matrix, Matrix([[1, 2], [3, 4]]), "sin factor")
