"""Tests del cálculo de rango, incluidos los casos simbólicos."""

from __future__ import annotations

import pytest
from sympy import Symbol, symbols

from mathutils.matrices.rank import decompose_matrix, print_rank, rank
from mathutils.matrices.utils import Matrix


class TestNumericRank:
    @pytest.mark.parametrize(
        "matrix, expected",
        [
            (Matrix([[1, 2], [3, 4]]), 2),
            (Matrix([[1, 2], [2, 4]]), 1),
            (Matrix([[0, 0], [0, 0]]), 0),
            (Matrix([[1, 2, 3], [4, 5, 6]]), 2),
            (Matrix([[1, 2, 3], [2, 4, 6]]), 1),
            (Matrix([[1, 2, 3], [0, 0, 0], [0, 0, 0]]), 1),
        ],
        ids=[f"RANK-NUM-{i:02d}" for i in range(1, 7)],
    )
    def test_numeric_rank(self, matrix, expected):
        assert rank(matrix) == expected

    def test_rank_of_zero_rectangular(self):
        assert rank(Matrix.zeros(3, 5)) == 0

    def test_rank_is_at_most_min_dimension(self):
        matrix = Matrix([[1, 2, 3], [4, 5, 6]])
        assert rank(matrix) <= min(matrix.shape)


class TestSymbolicRank:
    def test_two_by_two_symbolic_matrix(self):
        a = Symbol("a")
        result = rank(Matrix([[1, a], [a, 1]]))
        assert result == [
            ((a, [-1, 1]), 2),
            ((a, -1), 1),
            ((a, 1), 1),
        ]

    def test_two_by_two_symbolic_matrix_with_no_special_cases(self):
        a = Symbol("a")
        assert rank(Matrix([[1, a], [2, 2 * a]])) == 1

    def test_three_by_three_symbolic_structure(self):
        a, b = symbols("a b")
        result = rank(Matrix([[1, a, b], [a, 1, b], [b, b, 1]]))
        assert isinstance(result, list)
        assert result[0][0][0] == a
        assert isinstance(result[0][1], list)

    def test_symbolic_rectangular(self):
        a = Symbol("a")
        result = rank(Matrix([[1, 2, a], [2, 4, 2 * a]]))
        assert result == 1


class TestPrintRank:
    def test_print_numeric_rank(self, capsys):
        print_rank(2)
        assert "El rango de A = 2" in capsys.readouterr().out

    def test_print_symbolic_rank(self, capsys):
        a = Symbol("a")
        print_rank(rank(Matrix([[1, a], [a, 1]])))
        output = capsys.readouterr().out
        assert "Caso 1" in output
        assert "Caso 2" in output
        assert "Caso 3" in output


class TestDecomposeMatrix:
    def test_minors_of_two_by_three_matrix(self):
        minors = decompose_matrix([Matrix([[1, 2, 3], [4, 5, 6]])])
        assert len(minors) == 3
        assert all(minor.is_square for minor in minors)

    def test_minors_of_three_by_three_matrix(self):
        minors = decompose_matrix([Matrix([[1, 2, 3], [4, 5, 6], [7, 8, 9]])])
        assert len(minors) == 9
        assert all(minor.is_square for minor in minors)

    def test_multiple_matrices_are_concatenated(self):
        minors = decompose_matrix(
            [Matrix([[1, 2], [3, 4]]), Matrix([[5, 6], [7, 8]])]
        )
        assert len(minors) == 8

    def test_minors_are_unique_inside_each_matrix(self):
        minors = decompose_matrix([Matrix([[1, 2, 3], [4, 5, 6]])])
        unique = {tuple(minor.flat()) for minor in minors}
        assert len(minors) == len(unique)
